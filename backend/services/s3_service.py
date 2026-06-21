import boto3
from botocore.exceptions import NoCredentialsError, ClientError
from backend.config.aws_config import AWSConfig
from fastapi import HTTPException, UploadFile
import uuid

class S3Service:
    def __init__(self):
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=AWSConfig.AWS_ACCESS_KEY,
            aws_secret_access_key=AWSConfig.AWS_SECRET_KEY,
            region_name=AWSConfig.AWS_REGION
        )
        self.bucket_name = AWSConfig.AWS_BUCKET

    def upload_image_to_s3(self, file: UploadFile) -> str:
        allowed_extensions = {"image/jpeg", "image/png", "image/jpg", "image/gif", "image/webp"}
        if file.content_type not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Formato de archivo no permitido. Solo imágenes.")

        file_extension = file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"

        try:
            self.s3_client.upload_fileobj(
                file.file,
                self.bucket_name,
                unique_filename,
                ExtraArgs={"ContentType": file.content_type}
            )
            
            url = f"https://{self.bucket_name}.s3.{AWSConfig.AWS_REGION}.amazonaws.com/{unique_filename}"
            return url

        except NoCredentialsError:
            raise HTTPException(status_code=500, detail="Credenciales de AWS no encontradas.")
        except ClientError as e:
            raise HTTPException(status_code=500, detail=f"Error en S3 Client: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error interno al subir archivo: {str(e)}")

    def list_images_from_s3(self) -> list:
        try:
            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
            images_urls = []

            if "Contents" in response:
                for item in response["Contents"]:
                    key = item["Key"]
                    if key.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                        url = f"https://{self.bucket_name}.s3.{AWSConfig.AWS_REGION}.amazonaws.com/{key}"
                        images_urls.append({"key": key, "url": url})
            
            return list(reversed(images_urls))

        except ClientError as e:
            raise HTTPException(status_code=500, detail=f"Error al listar S3: {str(e)}")