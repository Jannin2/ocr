
import re
from typing import Tuple, Dict
from loguru import logger


class TextPostprocessor:

    def __init__(self):

        self.corrections = {
            'O': '0',
            'I': '1',
            'B': '8',
            'S': '5',
            'Z': '2',
            'G': '6',
        }


        self.plate_pattern = re.compile(r'^[A-Z]{3}[0-9]{3}$')

        self.flexible_pattern = re.compile(r'([A-Z]{3}[0-9]{3})')

    def process(self, text: str, confidence: float) -> Tuple[str, float, bool]:

        if not text:
            return "", 0.0, False


        cleaned = self._clean_text(text)



        if len(cleaned) != 6:
            logger.warning(f"Invalid length: {len(cleaned)} (expected 6). Attempting pattern extraction.")

            match = self.flexible_pattern.search(cleaned)

            if match:
                cleaned = match.group(0)
                logger.info(f"Successfully extracted valid 6-char pattern: {cleaned}")
            else:
                logger.warning(f"Pattern match failed for: {cleaned[:10]}...")
                return cleaned, confidence * 0.5, False


        corrected = self._apply_corrections(cleaned)

        is_valid = self.validate_format(corrected)

        adjusted_confidence = self._adjust_confidence(
            original=text,
            corrected=corrected,
            confidence=confidence,
            is_valid=is_valid
        )

        logger.info(f"Postprocessing: '{text}' → '{corrected}' (valid: {is_valid}, conf: {adjusted_confidence:.1f}%)")

        return corrected, adjusted_confidence, is_valid

    def _clean_text(self, text: str) -> str:

        cleaned = re.sub(r'[\s\-\.\,\:]', '', text)

        cleaned = cleaned.upper()


        cleaned = re.sub(r'[^A-Z0-9]', '', cleaned)

        return cleaned

    def _apply_corrections(self, text: str) -> str:

        if len(text) != 6:
            return text

        corrected = list(text)

        for i in range(3):
            char = corrected[i]

            if char.isdigit():

                reverse_map = {'0': 'O', '1': 'I', '8': 'B', '5': 'S', '2': 'Z'}
                if char in reverse_map:
                    corrected[i] = reverse_map[char]
                    logger.debug(f"Position {i}: {char} → {corrected[i]}")

        for i in range(3, 6):
            char = corrected[i]

            if char.isalpha():
                if char in self.corrections:
                    corrected[i] = self.corrections[char]
                    logger.debug(f"Position {i}: {char} → {corrected[i]}")

        return ''.join(corrected)

    def validate_format(self, text: str) -> bool:

        if not text or len(text) != 6:
            return False


        return bool(self.plate_pattern.match(text))

    def _adjust_confidence(
        self,
        original: str,
        corrected: str,
        confidence: float,
        is_valid: bool
    ) -> float:

        adjusted = confidence

        if original != corrected:
            num_corrections = sum(1 for o, c in zip(original, corrected) if o != c)
            penalty = min(num_corrections * 5, 20)
            adjusted -= penalty


        if not is_valid:
            adjusted *= 0.7

        if is_valid and original == corrected:
            adjusted = min(adjusted * 1.1, 100)

        return max(adjusted, 0.0)

    def get_correction_report(self, original: str, corrected: str) -> Dict[str, any]:

        corrections_made = []

        if len(original) == len(corrected):
            for i, (o, c) in enumerate(zip(original, corrected)):
                if o != c:
                    corrections_made.append({
                        'position': i,
                        'original': o,
                        'corrected': c
                    })

        return {
            'original_text': original,
            'corrected_text': corrected,
            'corrections_count': len(corrections_made),
            'corrections': corrections_made,
            'is_valid': self.validate_format(corrected)
        }