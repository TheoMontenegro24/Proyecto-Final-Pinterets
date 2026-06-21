from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlmodel import Session, select
from backend.config.db_config import get_session, Image, Comment, Like, User
from backend.services.s3_service import S3Service
from backend.services.auth_service import AuthService
from pydantic import BaseModel

router = APIRouter(prefix="/api/images", tags=["Images"])
s3_service = S3Service()

class CommentSchema(BaseModel):
    content: str

@router.get("")
def get_images(db: Session = Depends(get_session)):
    try:
        s3_images = s3_service.list_images_from_s3()
        
        for s3_img in s3_images:
            existing_img = db.exec(
                select(Image).where(Image.s3_key == s3_img["key"])
            ).first()
            
            if not existing_img:
                new_db_image = Image(s3_key=s3_img["key"], url=s3_img["url"])
                db.add(new_db_image)
        
        db.commit() 
        
        images = db.exec(select(Image).order_by(Image.created_at.desc())).all()
        result = []
        for img in images:
            result.append({
                "id": img.id,
                "url": img.url,
                "likes_count": len(img.likes)
            })
            
        return {"status": "success", "data": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en la sincronización: {str(e)}")

@router.get("/{image_id}")
def get_image_detail(image_id: int, db: Session = Depends(get_session)):
    img = db.get(Image, image_id)
    if not img:
        raise HTTPException(status_code=404, detail="Imagen no encontrada")
    
    comments_list = []
    for c in img.comments:
        comments_list.append({
            "id": c.id,
            "content": c.content,
            "username": c.user.username,
            "created_at": c.created_at.strftime("%Y-%m-%d %H:%M")
        })
        
    return {
        "status": "success",
        "data": {
            "id": img.id,
            "url": img.url,
            "likes_count": len(img.likes),
            "comments": comments_list
        }
    }


@router.post("/upload")
def upload_image(file: UploadFile = File(...), db: Session = Depends(get_session)):
    try:

        image_url = s3_service.upload_image_to_s3(file)

        new_image = Image(s3_key=file.filename, url=image_url)
        db.add(new_image)
        db.commit()
        
        return {"status": "success", "url": image_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{image_id}/like")
def toggle_like(image_id: int, db: Session = Depends(get_session), token_data: dict = Depends(AuthService.verify_token)):
    user_id = token_data["user_id"]
    
    existing_like = db.exec(select(Like).where(Like.image_id == image_id, Like.user_id == user_id)).first()
    
    if existing_like:
        db.delete(existing_like)
        db.commit()
        return {"status": "success", "action": "unliked"}
    else:
        new_like = Like(user_id=user_id, image_id=image_id)
        db.add(new_like)
        db.commit()
        return {"status": "success", "action": "liked"}

@router.post("/{image_id}/comment")
def add_comment(image_id: int, data: CommentSchema, db: Session = Depends(get_session), token_data: dict = Depends(AuthService.verify_token)):
    user_id = token_data["user_id"]
    
    new_comment = Comment(content=data.content, user_id=user_id, image_id=image_id)
    db.add(new_comment)
    db.commit()
    
    user = db.get(User, user_id)
    return {
        "status": "success", 
        "comment": {
            "content": new_comment.content,
            "username": user.username,
            "created_at": "Ahora mismo"
        }
    }