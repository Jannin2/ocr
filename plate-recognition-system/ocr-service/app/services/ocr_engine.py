"""
Motor OCR usando Tesseract - VERSIÓN MEJORADA
"""
import cv2
import numpy as np
import pytesseract
from typing import Tuple, Optional, List
from loguru import logger
import re


class OCREngine:
    """Motor de reconocimiento óptico de caracteres MEJORADO"""

    def __init__(self, config: str = None):
        """
        Inicializar motor OCR

        Args:
            config: Configuración de Tesseract
        """
        # Múltiples configuraciones para probar
        self.configs = [
            "--psm 7 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            "--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            "--psm 6 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            "--psm 11 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            "--psm 13 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
        ]

        self.plate_pattern = re.compile(r'^[A-Z]{3}[0-9]{3}$')

        # Verificar instalación de Tesseract
        try:
            version = pytesseract.get_tesseract_version()
            logger.info(f"✅ Tesseract version: {version}")
        except Exception as e:
            logger.error(f"❌ Tesseract not found: {e}")

    def preprocess_for_ocr(self, image: np.ndarray) -> List[np.ndarray]:
        """
        Generar múltiples versiones preprocesadas de la imagen

        Returns:
            Lista de imágenes preprocesadas
        """
        processed_images = []

        # Asegurar que sea escala de grises
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # IMPORTANTE: Redimensionar agresivamente si es muy pequeña
        h, w = gray.shape
        min_height = 80  # Altura mínima recomendada para Tesseract
        min_width = 240  # Ancho mínimo para 6 caracteres

        if h < min_height or w < min_width:
            scale = max(min_height / h, min_width / w, 2.0)  # Mínimo escala x2
            new_w = int(w * scale)
            new_h = int(h * scale)
            gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
            logger.info(f"📏 Imagen redimensionada: {w}x{h} → {new_w}x{new_h} (escala: {scale:.2f}x)")

        # Versión 1: OTSU threshold
        _, thresh1 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images.append(thresh1)

        # Versión 2: OTSU threshold invertido
        _, thresh2 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        processed_images.append(thresh2)

        # Versión 3: Adaptive threshold
        adaptive = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        processed_images.append(adaptive)

        # Versión 4: Con blur y threshold
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh3 = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images.append(thresh3)

        # Versión 5: CLAHE + threshold
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        _, thresh4 = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images.append(thresh4)

        # Versión 6: Escala de grises sin threshold (a veces funciona mejor)
        processed_images.append(gray)

        # Versión 7: Con sharpening
        kernel_sharpen = np.array([[-1,-1,-1],
                                   [-1, 9,-1],
                                   [-1,-1,-1]])
        sharpened = cv2.filter2D(gray, -1, kernel_sharpen)
        _, thresh5 = cv2.threshold(sharpened, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images.append(thresh5)

        logger.info(f"🎨 Generadas {len(processed_images)} versiones preprocesadas")
        return processed_images

    def read_plate(self, image: np.ndarray) -> Tuple[str, float]:
        """
        Leer texto de placa usando múltiples estrategias

        Args:
            image: Imagen de la placa

        Returns:
            Tupla (texto, confianza)
        """
        # Generar múltiples versiones preprocesadas
        processed_images = self.preprocess_for_ocr(image)

        best_result = ("", 0.0)
        all_results = []

        # Probar cada combinación de imagen + config
        for idx, processed in enumerate(processed_images):
            for config_idx, config in enumerate(self.configs):
                try:
                    # Ejecutar OCR
                    data = pytesseract.image_to_data(
                        processed,
                        config=config,
                        output_type=pytesseract.Output.DICT,
                        lang='spa+eng'  # Español + inglés
                    )

                    # Extraer texto y confianza
                    text, confidence = self._extract_best_text(data)

                    if text:
                        all_results.append({
                            'text': text,
                            'conf': confidence,
                            'img_idx': idx,
                            'cfg_idx': config_idx
                        })

                        # Actualizar mejor resultado
                        if confidence > best_result[1]:
                            best_result = (text, confidence)
                            logger.info(f"🎯 Nuevo mejor: '{text}' (conf: {confidence:.1f}%) [img:{idx} cfg:{config_idx}]")

                        # Si encontramos algo con buena confianza, seguir buscando igual
                        # para asegurar que tenemos el mejor

                except Exception as e:
                    logger.debug(f"Error en img:{idx} cfg:{config_idx} - {e}")
                    continue

        # Si tenemos resultados, analizar
        if all_results:
            logger.info(f"📊 Total de lecturas: {len(all_results)}")

            # Mostrar top 5
            all_results.sort(key=lambda x: x['conf'], reverse=True)
            for i, r in enumerate(all_results[:5]):
                logger.info(f"  {i+1}. '{r['text']}' ({r['conf']:.1f}%)")

        if best_result[0]:
            logger.info(f"✅ Resultado final: '{best_result[0]}' (confidence: {best_result[1]:.1f}%)")
        else:
            logger.warning("❌ No se pudo extraer texto de la placa")

        return best_result

    def _extract_best_text(self, data: dict) -> Tuple[str, float]:
        """
        Extraer el mejor texto de los datos de Tesseract

        Args:
            data: Diccionario de datos de Tesseract

        Returns:
            Tupla (texto, confianza promedio)
        """
        texts = []
        confidences = []

        for i, text in enumerate(data['text']):
            conf = float(data['conf'][i])

            # Filtrar resultados con baja confianza o vacíos
            if conf > 30 and text.strip():  # Bajamos umbral de 0 a 30
                cleaned = self._clean_text(text)
                if cleaned:
                    texts.append(cleaned)
                    confidences.append(conf)

        if not texts:
            return "", 0.0

        # Combinar textos
        combined_text = "".join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        return combined_text, avg_confidence

    def _clean_text(self, text: str) -> str:
        """
        Limpiar texto OCR

        Args:
            text: Texto crudo

        Returns:
            Texto limpio
        """
        # Eliminar espacios y caracteres no válidos
        cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
        return cleaned

    def read_plate_multiple_configs(self, image: np.ndarray) -> Tuple[str, float, str]:
        """
        DEPRECATED: Usar read_plate() en su lugar
        """
        text, conf = self.read_plate(image)
        return text, conf, "multi_strategy"

    def validate_plate_format(self, text: str) -> bool:
        """
        Validar formato de placa colombiana (ABC123)

        Args:
            text: Texto a validar

        Returns:
            True si cumple el formato
        """
        if not text or len(text) != 6:
            return False

        return bool(self.plate_pattern.match(text))

    def is_available(self) -> bool:
        """Verificar si Tesseract está disponible"""
        try:
            pytesseract.get_tesseract_version()
            return True
        except:
            return False

    def get_version(self) -> str:
        """Obtener versión de Tesseract"""
        try:
            return str(pytesseract.get_tesseract_version())
        except:
            return "Unknown"