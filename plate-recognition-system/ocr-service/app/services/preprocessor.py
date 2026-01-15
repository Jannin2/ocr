# ocr-service/app/services/preprocessor.py
"""
Módulo de preprocesamiento de imágenes
Implementa técnicas de Computer Vision para mejorar la calidad de las imágenes
"""
import cv2
import numpy as np
from typing import Tuple, Optional, List
from loguru import logger


class ImagePreprocessor:
    """Preprocesador de imágenes para OCR"""

    def __init__(self):
        """Inicializar preprocesador"""
        logger.info("ImagePreprocessor inicializado.")
        self.steps_log = []

    def reset_log(self):
        """Resetear log de pasos"""
        self.steps_log = []

    def enhance_plate_region(self, image: np.ndarray) -> np.ndarray:
        """
        Mejorar región de placa específicamente
        Optimizado para placas amarillas colombianas
        """
        self.reset_log()

        # Guardar imagen original para debug
        original = image.copy()

        # Convertir a escala de grises si es necesario
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # IMPORTANTE: Para placas amarillas, usar canal amarillo/azul
            # Placas amarillas tienen mucho amarillo (R+G, poco B)
            # Convertir a HSV para mejor detección
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

            # Extraer canal de saturación (ayuda con amarillo)
            s_channel = hsv[:, :, 1]

            # Combinar con escala de grises
            gray = cv2.addWeighted(gray, 0.7, s_channel, 0.3, 0)
            self.steps_log.append("yellow_plate_enhancement")
        else:
            gray = image.copy()

        # Redimensionar agresivamente si es muy pequeña
        h, w = gray.shape[:2]
        min_height = 100  # Aumentado para mejor OCR
        min_width = 300   # Aumentado para 6 caracteres

        if h < min_height or w < min_width:
            scale = max(min_height / h, min_width / w, 3.0)  # Mínimo 3x
            new_w = int(w * scale)
            new_h = int(h * scale)
            gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
            self.steps_log.append(f"resize_to_{new_w}x{new_h}")
            logger.info(f"📏 Redimensionado agresivo: {w}x{h} → {new_w}x{new_h} (escala: {scale:.2f}x)")

        # Aplicar preprocesamiento completo
        processed = self._full_preprocessing(gray)

        # Inversión automática si es necesario
        mean_val = np.mean(processed)
        if mean_val < 127:
            processed = cv2.bitwise_not(processed)
            self.steps_log.append("invert")

        return processed

    def _full_preprocessing(self, image: np.ndarray) -> np.ndarray:
        """Preprocesamiento completo según documento"""

        # Si la imagen es a color, convertir a gris
        if len(image.shape) == 3:
            self.steps_log.append("grayscale")
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # 1. Denoise con GaussianBlur
        self.steps_log.append("gaussian_blur")
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # 2. Aumento de contraste con CLAHE
        self.steps_log.append("clahe")
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        contrasted = clahe.apply(blurred)

        # 3. Binarización adaptativa
        self.steps_log.append("adaptive_threshold")
        binary = cv2.adaptiveThreshold(
            contrasted, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        # 4. Deskew (corrección de rotación)
        self.steps_log.append("deskew")
        deskewed = self._deskew(binary)

        # 5. Morphological operations
        self.steps_log.append("morphology")
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        morph = cv2.morphologyEx(deskewed, cv2.MORPH_CLOSE, kernel)

        return morph

    def _deskew(self, image: np.ndarray) -> np.ndarray:
        """
        Corregir inclinación de la imagen usando minAreaRect
        """
        try:
            coords = np.column_stack(np.where(image > 0))
            if len(coords) < 5:  # Necesitamos al menos 5 puntos
                return image

            angle = cv2.minAreaRect(coords)[-1]

            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle

            # Solo aplicar si la rotación es significativa
            if abs(angle) < 0.5:
                return image

            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                image, M, (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )

            logger.debug(f"Deskew aplicado: {angle:.2f} grados.")
            return rotated

        except Exception as e:
            logger.warning(f"Deskew failed: {e}")
            return image

    def detect_plate_by_contours(self, image: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Detectar placa usando detección de contornos (fallback method)

        Args:
            image: Imagen completa (BGR o escala de grises)

        Returns:
            Tupla (x, y, w, h) o None si no se encuentra
        """
        try:
            logger.info("🔍 Detectando placa por contornos...")

            # Convertir a escala de grises si es necesario
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()

            # Preprocesamiento
            blur = cv2.GaussianBlur(gray, (5, 5), 0)

            # Edge detection
            edges = cv2.Canny(blur, 30, 200)

            # Encontrar contornos
            contours, _ = cv2.findContours(
                edges,
                cv2.RETR_TREE,
                cv2.CHAIN_APPROX_SIMPLE
            )

            logger.info(f"📊 Encontrados {len(contours)} contornos")

            # Filtrar por área y aspecto ratio
            candidates = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h if h > 0 else 0
                area = w * h

                # Placas colombianas tienen aspect ratio ~3:1
                if 2.0 < aspect_ratio < 5.0 and area > 2000:
                    candidates.append((x, y, w, h, area))
                    logger.debug(f"  Candidato: {w}x{h} at ({x},{y}), ratio={aspect_ratio:.2f}")

            if not candidates:
                logger.warning("⚠️ No se encontraron candidatos por contornos")
                return None

            # Ordenar por área y retornar la más grande
            candidates.sort(key=lambda x: x[4], reverse=True)
            x, y, w, h, area = candidates[0]

            logger.info(f"✅ Placa detectada por contornos: {w}x{h} at ({x},{y})")
            return (x, y, w, h)

        except Exception as e:
            logger.error(f"❌ Error en detección por contornos: {e}")
            return None

    def validate_image(self, image: np.ndarray) -> bool:
        """
        Validar que la imagen sea válida para procesamiento
        """
        if image is None or image.size == 0:
            return False

        h, w = image.shape[:2]
        if h < 20 or w < 20:
            return False

        return True