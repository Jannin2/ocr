

from pydantic import BaseModel, Field
from typing import Optional, List



class PlateDetection(BaseModel):
    """Modelo para los resultados de la detección de placa."""
    x: int = Field(..., description="Coordenada X del límite superior izquierdo.")
    y: int = Field(..., description="Coordenada Y del límite superior izquierdo.")
    width: int = Field(..., description="Ancho del bounding box.")
    height: int = Field(..., description="Alto del bounding box.")
    confidence: float = Field(..., description="Confianza del modelo de detección (YOLOv8).")
    label: str = Field(..., description="Etiqueta del objeto detectado (e.g., 'license plate').")


class OCRResultData(BaseModel):
    """Modelo de datos principal para el resultado del OCR."""
    plate_text: str = Field(..., description="Texto de la placa reconocido.")
    confidence: float = Field(..., description="Confianza promedio del reconocimiento (0-100).")
    is_valid_format: bool = Field(..., description="Indica si el texto cumple con el formato ABC123.")
    processing_time: float = Field(..., description="Tiempo total de procesamiento en segundos.")
    method: str = Field("YOLOv8 + Tesseract", description="Método de reconocimiento utilizado.")
    detections: Optional[List[PlateDetection]] = Field(None, description="Lista de detecciones de placa.")
    original_text: Optional[str] = Field(None, description="Texto crudo antes del postprocesamiento.")