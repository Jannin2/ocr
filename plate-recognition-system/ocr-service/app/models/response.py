
from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, Any
from starlette.status import HTTP_200_OK
from .schemas import OCRResultData
T = TypeVar('T')

class APIResponse(BaseModel, Generic[T]):
    """Modelo de respuesta estándar para la API."""
    success: bool = Field(True, description="Estado de la solicitud.")
    status_code: int = Field(HTTP_200_OK, description="Código de estado HTTP.")
    message: str = Field("Operación exitosa", description="Mensaje de la respuesta.")
    data: Optional[T] = Field(None, description="Datos de la respuesta (payload).")
    error: Optional[Any] = Field(None, description="Detalles del error, si la solicitud falló.")


OCRResponse = APIResponse[OCRResultData]
HealthResponse = APIResponse[dict]