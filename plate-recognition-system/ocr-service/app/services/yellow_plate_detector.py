"""
Detector especializado para placas amarillas colombianas
Colocar en: ocr-service/app/services/yellow_plate_detector.py
"""
import cv2
import numpy as np
from typing import Optional, Tuple, List
from loguru import logger


class YellowPlateDetector:
    """Detector especializado para placas amarillas colombianas"""

    def __init__(self):
        """Inicializar detector"""
        # Rangos HSV para amarillo (placas colombianas)
        self.lower_yellow1 = np.array([15, 80, 80])
        self.upper_yellow1 = np.array([35, 255, 255])

        # Segundo rango para amarillos más claros
        self.lower_yellow2 = np.array([20, 100, 100])
        self.upper_yellow2 = np.array([30, 255, 255])

    def detect(self, image: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Detectar placa amarilla en la imagen

        Returns:
            Tupla (x, y, w, h) o None
        """
        try:
            logger.info("🟨 Iniciando detección de placa amarilla...")

            # Convertir a HSV
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

            # Crear máscaras de amarillo
            mask1 = cv2.inRange(hsv, self.lower_yellow1, self.upper_yellow1)
            mask2 = cv2.inRange(hsv, self.lower_yellow2, self.upper_yellow2)
            mask = cv2.bitwise_or(mask1, mask2)

            # Morfología para limpiar ruido
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

            # Guardar máscara para debug
            try:
                cv2.imwrite("debug_output/yellow_mask.jpg", mask)
                logger.info("💾 Máscara amarilla guardada: debug_output/yellow_mask.jpg")
            except:
                pass

            # Encontrar contornos en la máscara
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            logger.info(f"📊 Encontrados {len(contours)} contornos amarillos")

            candidates = []

            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                area = w * h
                aspect_ratio = w / h if h > 0 else 0

                # Filtros estrictos para placas
                if area < 1000:  # Área mínima
                    continue

                if not (1.8 < aspect_ratio < 5.5):  # Aspecto de placa
                    continue

                # Calcular qué tan rectangular es
                contour_area = cv2.contourArea(contour)
                rect_area = w * h
                rectangularity = contour_area / rect_area if rect_area > 0 else 0

                if rectangularity < 0.7:  # Debe ser muy rectangular
                    continue

                # Calcular porcentaje de amarillo dentro del bounding box
                roi_mask = mask[y:y+h, x:x+w]
                yellow_pixels = np.sum(roi_mask > 0)
                total_pixels = w * h
                yellow_percentage = (yellow_pixels / total_pixels) * 100

                if yellow_percentage < 40:  # Al menos 40% amarillo
                    continue

                # Validar posición: placas suelen estar en 1/3 inferior de la imagen
                img_h = image.shape[0]
                relative_y = y / img_h

                if relative_y < 0.3:  # Muy arriba, probablemente no es placa
                    position_score = 0.5
                elif relative_y > 0.4:  # En el tercio inferior, muy probable
                    position_score = 1.5
                else:
                    position_score = 1.0

                # Score compuesto
                score = (
                    rectangularity * 100 +
                    yellow_percentage +
                    (area / 1000) +
                    position_score * 50
                )

                candidates.append({
                    'bbox': (x, y, w, h),
                    'area': area,
                    'ratio': aspect_ratio,
                    'rect': rectangularity,
                    'yellow_pct': yellow_percentage,
                    'score': score
                })

                logger.debug(
                    f"  Candidato: {w}x{h} at ({x},{y}), "
                    f"ratio={aspect_ratio:.2f}, rect={rectangularity:.2f}, "
                    f"yellow={yellow_percentage:.1f}%, score={score:.1f}"
                )

            if not candidates:
                logger.warning("⚠️ No se encontraron candidatos amarillos válidos")
                return None

            # Ordenar por score
            candidates.sort(key=lambda c: c['score'], reverse=True)

            best = candidates[0]
            x, y, w, h = best['bbox']

            logger.info(
                f"✅ Mejor placa amarilla: {w}x{h} at ({x},{y}), "
                f"score={best['score']:.1f}, yellow={best['yellow_pct']:.1f}%"
            )

            return (x, y, w, h)

        except Exception as e:
            logger.error(f"❌ Error en detección amarilla: {e}", exc_info=True)
            return None