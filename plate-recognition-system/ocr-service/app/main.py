
from fastapi import FastAPI
from loguru import logger
import uvicorn
from .config import settings
from .routes import health, ocr

logger.add(
    "file_{time}.log", 
    level=settings.LOG_LEVEL.upper(), 
    rotation="10 MB", 
    compression="zip"
)

def create_application() -> FastAPI:
    """Crea y configura la instancia de FastAPI."""
    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None
    )

    application.include_router(health.router, prefix="")
    application.include_router(ocr.router, prefix="/api/v1/ocr/detect")
    
    @application.on_event("startup")
    async def startup_event():
        logger.info(f"--- {settings.APP_NAME} v{settings.APP_VERSION} iniciando... ---")
        if settings.DEBUG:
            logger.info("Modo DEBUG activado.")
            
    return application

app = create_application()

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app", 
        host=settings.HOST, 
        port=settings.PORT, 
        reload=settings.DEBUG
    )