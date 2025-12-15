
import cv2
import numpy as np
import base64
from typing import Optional
from loguru import logger

def bytes_to_cv2(image_bytes: bytes) -> Optional[np.ndarray]:
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img_np is None:
            raise ValueError("No se pudo decodificar la imagen.")
        return img_np
    except Exception as e:
        logger.error(f"Error al convertir bytes a cv2: {e}")
        return None

def cv2_to_bytes(image_np: np.ndarray, format: str = 'png') -> Optional[bytes]:
    try:
        _, buffer = cv2.imencode(f'.{format}', image_np)
        return buffer.tobytes()
    except Exception as e:
        logger.error(f"Error al convertir cv2 a bytes: {e}")
        return None

def cv2_to_base64(image_np: np.ndarray, format: str = 'png') -> Optional[str]:
    image_bytes = cv2_to_bytes(image_np, format)
    if image_bytes:
        return base64.b64encode(image_bytes).decode('utf-8')
    return None

def base64_to_cv2(base64_string: str) -> Optional[np.ndarray]:
    try:
        img_bytes = base64.b64decode(base64_string)
        return bytes_to_cv2(img_bytes)
    except Exception as e:
        logger.error(f"Error al convertir base64 a cv2: {e}")
        return None