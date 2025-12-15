
import cv2
import numpy as np
import pytesseract
from typing import Tuple, Optional
from loguru import logger
import re


class OCREngine:

    def __init__(self, config: str = None):

        self.config = config or "--psm 7 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        self.plate_pattern = re.compile(r'^[A-Z]{3}[0-9]{3}$')
        
        try:
            version = pytesseract.get_tesseract_version()
            logger.info(f"✅ Tesseract version: {version}")
        except Exception as e:
            logger.error(f"❌ Tesseract not found: {e}")
    
    def read_plate(self, image: np.ndarray) -> Tuple[str, float]:

        try:
            if len(image.shape) == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            data = pytesseract.image_to_data(
                image,
                config=self.config,
                output_type=pytesseract.Output.DICT
            )
            
            text, confidence = self._extract_best_text(data)
            
            if text:
                logger.info(f"OCR result: '{text}' (confidence: {confidence:.1f}%)")
            else:
                logger.warning("OCR returned empty text")
            
            return text, confidence
        
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return "", 0.0
    
    def _extract_best_text(self, data: dict) -> Tuple[str, float]:

        texts = []
        confidences = []
        
        for i, text in enumerate(data['text']):
            conf = float(data['conf'][i])
            
            if conf > 0 and text.strip():
                cleaned = self._clean_text(text)
                if cleaned:
                    texts.append(cleaned)
                    confidences.append(conf)
        
        if not texts:
            return "", 0.0
        
        combined_text = "".join(texts)
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return combined_text, avg_confidence
    
    def _clean_text(self, text: str) -> str:


        cleaned = text.upper()
        cleaned = re.sub(r'[^\w]', '', cleaned)
        return cleaned
    
    def read_plate_multiple_configs(self, image: np.ndarray) -> Tuple[str, float, str]:

        configs = [
            ("psm7", "--psm 7 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
            ("psm8", "--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
            ("psm11", "--psm 11 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"), # Volvemos al que generó ruido
        ]
        
        best_result = ("", 0.0, "none")
        
        for config_name, config_str in configs:
            try:
                data = pytesseract.image_to_data(
                    image,
                    config=config_str,
                    output_type=pytesseract.Output.DICT
                )
                
                text, conf = self._extract_best_text(data)
                
                if conf > best_result[1]:
                    best_result = (text, conf, config_name)
            
            except Exception as e:
                logger.debug(f"Config {config_name} failed: {e}")
                continue
        
        logger.info(f"Best config: {best_result[2]} - Text: '{best_result[0]}' - Conf: {best_result[1]:.1f}%")
        return best_result
    
    def validate_plate_format(self, text: str) -> bool:

        if not text or len(text) != 6:
            return False
        
        return bool(self.plate_pattern.match(text))
    
    def is_available(self) -> bool:
        try:
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
    
    def get_version(self) -> str:
        try:
            return str(pytesseract.get_tesseract_version())
        except:
            return "Unknown"