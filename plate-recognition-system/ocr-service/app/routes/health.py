
from fastapi import APIRouter
from loguru import logger
from ..models.response import HealthResponse
from ..config import settings
from ..services.ocr_engine import OCREngine

router = APIRouter()
ocr_engine = OCREngine()

@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():

    is_tesseract_available = ocr_engine.is_available()
    tesseract_version = ocr_engine.get_version()
    
    status = "UP" if is_tesseract_available else "DEGRADED"
    status_code = 200 if is_tesseract_available else 503
    
    response_data = {
        "service_status": status,
        "app_name": settings.APP_NAME,
        "app_version": settings.APP_VERSION,
        "tesseract_available": is_tesseract_available,
        "tesseract_version": tesseract_version,
        "use_yolo": settings.USE_YOLO
    }

    if status == "DEGRADED":
        logger.error("Tesseract no está disponible. El OCR no funcionará correctamente.")
        message = "Servicio con degradación: Tesseract no encontrado."
    else:
        message = "Servicio en óptimas condiciones."
        
    return HealthResponse(
        success=status == "UP", 
        status_code=status_code,
        message=message, 
        data=response_data
    )