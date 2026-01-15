from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "OCR Plate Recognition Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    TESSERACT_CMD: str = "/usr/bin/tesseract"
    TESSERACT_CONFIG: str = "--psm 7 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

    YOLO_MODEL_PATH: str = "models/yolov8n.pt"
    YOLO_CONFIDENCE: float = 0.25
    YOLO_IOU_THRESHOLD: float = 0.45
    USE_YOLO: bool = False

    MIN_CONFIDENCE: float = 50.0

    MAX_IMAGE_SIZE: int = 5242880
    MIN_PLATE_WIDTH: int = 100
    MIN_PLATE_HEIGHT: int = 30

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        extra='ignore'
    )

settings = Settings()

# Esta es la función que el archivo ocr.py necesita:
def get_settings():
    return settings