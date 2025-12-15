import imutils
import cv2
import numpy as np
import os
from ultralytics import YOLO
from typing import Optional, List, Tuple
from loguru import logger
from pathlib import Path
from ..models.schemas import PlateDetection
from ..config import settings

class PlateDetector:


    def __init__(self):
        self.model_path = settings.YOLO_MODEL_PATH
        self.confidence_threshold = settings.YOLO_CONFIDENCE
        self.iou_threshold = settings.YOLO_IOU_THRESHOLD
        self.use_yolo = settings.USE_YOLO
        self.model: Optional[YOLO] = None

        if self.use_yolo:
            self._load_model()
        else:
            logger.warning("YOLOv8 está deshabilitado por configuración. Usando detección fallback.")


    def _load_model(self):
        """Carga el modelo YOLOv8 si el archivo existe."""
        if Path(self.model_path).exists():
            try:

                self.model = YOLO(self.model_path)
                logger.info(f"✅ Modelo YOLOv8 cargado desde: {self.model_path}")
            except Exception as e:
                logger.error(f"❌ Error al cargar modelo YOLOv8: {e}. Usando detección fallback.")
                self.model = None
                self.use_yolo = False
        else:
            logger.error(f"❌ Archivo de modelo YOLOv8 no encontrado en: {self.model_path}. Usando detección fallback.")
            self.use_yolo = False

    def detect_and_crop_plate(self, image: np.ndarray) -> Tuple[Optional[np.ndarray], List[PlateDetection]]:

        if self.model and self.use_yolo:
            cropped_image, detections = self._yolo_detect(image)
        else:
            cropped_image, detections = self._fallback_detect(image)

        if settings.DEBUG and cropped_image is not None:
            self._save_debug_image(cropped_image, "detected_plate_final.jpg")

        return cropped_image, detections
    def _yolo_detect(self, image: np.ndarray) -> Tuple[Optional[np.ndarray], List[PlateDetection]]:
        """Lógica de detección con YOLOv8."""
        logger.info("Iniciando detección con YOLOv8...")
        results = self.model.predict(
            source=image,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            classes=None,
            verbose=False
        )

        detections: List[PlateDetection] = []
        cropped_image: Optional[np.ndarray] = None

        if results:
            res = results[0]
            if res.boxes:
                for box in res.boxes:
                    conf = box.conf.item() * 100
                    cls = int(box.cls.item())
                    label = res.names[cls] if res.names and cls < len(res.names) else "plate"

                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                    det = PlateDetection(
                        x=x1,
                        y=y1,
                        width=x2 - x1,
                        height=y2 - y1,
                        confidence=conf,
                        label=label
                    )
                    detections.append(det)

                best_det = max(detections, key=lambda d: d.confidence, default=None)

                if best_det:
                    x1, y1 = best_det.x, best_det.y
                    x2, y2 = x1 + best_det.width, y1 + best_det.height

                    h, w, _ = image.shape
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w, x2), min(h, y2)

                    cropped_image = image[y1:y2, x1:x2]
                    logger.info(f"YOLOv8 detectó {len(detections)} placas. Recortada con confianza: {best_det.confidence:.1f}%")

        return cropped_image, detections


    def _fallback_detect(self, image: np.ndarray) -> Tuple[Optional[np.ndarray], List[PlateDetection]]:

        logger.info("Iniciando detección de FALLBACK (contornos)...")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        bfilter = cv2.bilateralFilter(gray, 11, 17, 17)

        edged = cv2.Canny(bfilter, 20, 200)

        keypoints = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = imutils.grab_contours(keypoints)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10] # Top 10 áreas

        location: Optional[np.ndarray] = None
        detections: List[PlateDetection] = []

        for contour in contours:
            approx = cv2.approxPolyDP(contour, 10, True)
            if len(approx) == 4:
                location = approx

                x, y, w, h = cv2.boundingRect(location)

                aspect_ratio = w / h
                area = w * h

                if (1.5 < aspect_ratio < 4.5) and (area > 500):


                    x1, y1 = x, y
                    x2, y2 = x + w, y + h

                    det = PlateDetection(
                        x=x1,
                        y=y1,
                        width=w,
                        height=h,
                        confidence=50.0,
                        label="fallback_plate"
                    )
                    detections.append(det)

                    logger.info(f"Fallback detectó placa en: x={x}, y={y}, w={w}, h={h}")


                    cropped_image = image[y:y+h, x:x+w]
                    return cropped_image, detections

        logger.warning("Detección de fallback fallida. No se detectó placa.")
        return None, detections

    def _save_debug_image(self, image: np.ndarray, filename: str):
            try:
                 output_dir = "/app/debug_output"
                 os.makedirs(output_dir, exist_ok=True)

                 cv2.imwrite(os.path.join(output_dir, filename), image)
                 logger.info(f"📢 DEBUG: Imagen de placa detectada guardada en /app/debug_output/{filename}")
            except Exception as e:
                 logger.error(f"❌ Error al guardar la imagen de debug: {e}")