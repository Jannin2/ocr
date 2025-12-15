# ocr-service/app/services/preprocessor.py

import cv2
import numpy as np
from typing import Optional
from loguru import logger
import imutils


class ImagePreprocessor:
    """Clase para aplicar técnicas de preprocesamiento a imágenes de placa."""

    def __init__(self):
        logger.info("ImagePreprocessor inicializado.")

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        Aplica un pipeline de preprocesamiento para mejorar la imagen para OCR.
        
        Técnicas: Escala de grises, Denoise, CLAHE, Binarización Adaptativa.
        """
        if image is None:
            logger.error("Imagen de entrada es None.")
            return None

        # 1. Conversión a escala de grises
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        logger.debug("Paso 1: Escala de grises.")


        _, binarized = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        logger.debug("Paso 2: Binarización (Otsu).")

        return binarized

    def deskew(self, image: np.ndarray) -> np.ndarray:
        """Corrige la inclinación (deskew) de la placa usando detección de contornos."""
        # Se asume que 'image' es la placa recortada y preprocesada (binaria o escala de grises)
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Encontrar contornos
        contours = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = imutils.grab_contours(contours)
        
        # Encontrar el contorno más grande (que debería ser la placa)
        if not contours:
            logger.warning("No se encontraron contornos para Deskew. Se devuelve imagen original.")
            return image
            
        c = max(contours, key=cv2.contourArea)
        
        # Obtener el bounding box de área mínima rotado
        rect = cv2.minAreaRect(c)
        angle = rect[-1]
        
        # Ajustar el ángulo de rotación para corrección
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
            
        logger.debug(f"Deskew: Ángulo detectado: {angle:.2f} grados.")

        # Rotar la imagen para corregir
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

        return rotated