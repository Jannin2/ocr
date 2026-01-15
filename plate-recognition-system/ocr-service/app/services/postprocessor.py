import re
from typing import Tuple, Dict
from loguru import logger

class TextPostprocessor:
    def __init__(self):
        # Mapa de corrección: Carácter OCR -> Carácter Real
        self.to_numbers = {'O': '0', 'I': '1', 'B': '8', 'S': '5', 'Z': '2', 'G': '6', 'Q': '0', 'D': '0'}
        self.to_letters = {'0': 'O', '1': 'I', '8': 'B', '5': 'S', '2': 'Z', '6': 'G'}

        # Patrón estándar Colombia: 3 letras y 3 números (Ej: AAA123)
        self.plate_pattern = re.compile(r'^[A-Z]{3}[0-9]{3}$')

        # Patrón flexible para extraer la placa de cadenas ruidosas
        self.flexible_pattern = re.compile(r'([A-Z]{3}[0-9]{3})')

    def process(self, text: str, confidence: float) -> Tuple[str, float, bool]:
        if not text:
            return "", 0.0, False

        # 1. Limpieza inicial de ruido
        cleaned = self._clean_text(text)

        # 2. Si no tiene 6 caracteres, intentamos extraer el patrón si existe
        if len(cleaned) != 6:
            match = self.flexible_pattern.search(cleaned)
            if match:
                cleaned = match.group(0)
                logger.info(f"Patrón extraído de ruido: {cleaned}")
            else:
                # Si sigue sin tener 6, devolvemos lo que hay pero marcado como inválido
                return cleaned, confidence * 0.5, False

        # 3. Aplicar correcciones inteligentes basadas en la posición
        corrected = self._apply_corrections(cleaned)

        # 4. Validar formato final
        is_valid = self.validate_format(corrected)

        # 5. Ajustar confianza: si es un formato válido, premiamos la confianza
        adjusted_confidence = self._adjust_confidence(text, corrected, confidence, is_valid)

        logger.info(f"Post-procesado: '{text}' -> '{corrected}' (Válido: {is_valid})")
        return corrected, adjusted_confidence, is_valid

    def _clean_text(self, text: str) -> str:
        """Elimina espacios, guiones y caracteres especiales comunes del OCR."""
        # Quitamos espacios, guiones, barras, puntos y comas
        cleaned = re.sub(r'[\s\-\.\,\:\|_\\]', '', text)
        cleaned = cleaned.upper()
        # Filtramos para que solo queden letras y números
        cleaned = re.sub(r'[^A-Z0-9]', '', cleaned)
        return cleaned

    def _apply_corrections(self, text: str) -> str:
        """Corrige caracteres según su posición (0-2 letras, 3-5 números)."""
        if len(text) != 6:
            return text

        chars = list(text)

        # Posiciones 0, 1, 2: DEBEN SER LETRAS
        for i in range(3):
            if chars[i].isdigit():
                if chars[i] in self.to_letters:
                    chars[i] = self.to_letters[chars[i]]

        # Posiciones 3, 4, 5: DEBEN SER NÚMEROS
        for i in range(3, 6):
            if chars[i].isalpha():
                if chars[i] in self.to_numbers:
                    chars[i] = self.to_numbers[chars[i]]

        return ''.join(chars)

    def validate_format(self, text: str) -> bool:
        if not text or len(text) != 6:
            return False
        return bool(self.plate_pattern.match(text))

    def _adjust_confidence(self, original: str, corrected: str, confidence: float, is_valid: bool) -> float:
        adjusted = confidence
        # Penalizar si hubo muchos cambios
        if original != corrected:
            diff = sum(1 for a, b in zip(original, corrected) if a != b)
            adjusted -= (diff * 5)

        # Si el formato es válido, aseguramos una confianza mínima si la base era buena
        if is_valid:
            adjusted = max(adjusted, 75.0) if confidence > 50 else adjusted
        else:
            adjusted *= 0.5 # Gran penalización si no cumple el formato

        return max(0.0, min(100.0, adjusted))