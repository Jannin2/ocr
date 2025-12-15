
import re
from fastapi import HTTPException, status
from loguru import logger
from typing import Optional

PLATE_PATTERN = re.compile(r'^[A-Z]{3}[0-9]{3}$')

def validate_plate_format(plate_text: str) -> bool:

    if not plate_text or len(plate_text) != 6:
        return False
    
    return bool(PLATE_PATTERN.match(plate_text))

def validate_image_format(content_type: Optional[str]) -> bool:

    if not content_type:
        return False
        
    accepted_formats = ['image/jpeg', 'image/png', 'image/webp', 'image/tiff']
    return content_type.lower() in accepted_formats

def check_image_size(file_size: int, max_size: int):

    if file_size > max_size:
        max_size_mb = max_size / (1024 * 1024)
        logger.warning(f"El tamaño del archivo ({file_size} bytes) excede el límite máximo de {max_size_mb:.1f} MB")
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El archivo de imagen es demasiado grande. Máximo permitido: {max_size_mb:.1f} MB"
        )