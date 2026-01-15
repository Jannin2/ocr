"""
FastAPI Application - OCR Service
Servicio de reconocimiento de placas vehiculares
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys

from app.config import get_settings
from app.routes import ocr

# Configurar logging
logger.remove()
logger.add(sys.stderr, level="INFO")
logger.add("logs/ocr_service.log", rotation="10 MB", level="DEBUG")

# Inicializar configuración
settings = get_settings()

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Servicio de reconocimiento óptico de placas vehiculares"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(ocr.router, prefix="/api/v1/ocr", tags=["OCR"])


@app.on_event("startup")
async def startup_event():
    """Evento de inicio"""
    logger.info("="*60)
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info("="*60)
    logger.info(f"🐛 Modo DEBUG: {settings.DEBUG}")
    logger.info(f"🌐 Host: {settings.HOST}:{settings.PORT}")
    logger.info("="*60)


@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "endpoints": {
            "health": "/health",
            "ocr": "/api/v1/ocr/detect/",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    from app.services.detector import PlateDetector
    from app.services.ocr_engine import OCREngine

    # Instanciar servicios para verificar
    detector = PlateDetector()
    ocr_engine = OCREngine()

    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "tesseract_available": ocr_engine.is_available(),
        "tesseract_version": ocr_engine.get_version(),
        "yolo_available": detector.is_available(),
        "yolo_info": detector.get_model_info()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )