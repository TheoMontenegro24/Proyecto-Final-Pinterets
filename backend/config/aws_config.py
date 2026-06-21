import os
from dotenv import load_dotenv

load_dotenv()

class AWSConfig:
    AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
    AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")
    AWS_REGION = os.getenv("AWS_REGION")
    AWS_BUCKET = os.getenv("AWS_BUCKET")

    @classmethod
    def validate_config(cls):
        required = ["AWS_ACCESS_KEY", "AWS_SECRET_KEY", "AWS_REGION", "AWS_BUCKET"]
        missing = [field for field in required if not getattr(cls, field)]
        if missing:
            raise RuntimeError(f"Faltan variables de entorno esenciales: {', '.join(missing)}")

AWSConfig.validate_config()