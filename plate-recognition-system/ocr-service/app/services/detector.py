"""
Módulo de detección de placas usando YOLOv8
"""
import cv2
import numpy as np
from typing import Optional, Tuple
from loguru import logger
from pathlib import Path
import os


class PlateDetector:
    """Detector de placas vehiculares usando YOLO"""

    def __init__(self, model_path: str = "./models/yolov8n.pt", confidence: float = 0.25):
        """
        Inicializar detector YOLO

        Args:
            model_path: Ruta al modelo YOLO (.pt)
            confidence: Umbral de confianza (0-1)
        """
        self.model_path = Path(model_path)
        self.confidence = confidence
        self.model = None
        self.model_loaded = False

        self._load_model()

    def _load_model(self):
        """Cargar modelo YOLO"""
        try:
            from ultralytics import YOLO

            # Intentar cargar modelo desde ruta especificada
            if self.model_path.exists():
                logger.info(f"📂 Cargando modelo desde: {self.model_path}")
                self.model = YOLO(str(self.model_path))
            else:
                logger.warning(f"⚠️ Modelo no encontrado en {self.model_path}")
                logger.info("📥 Descargando YOLOv8n por defecto...")
                self.model = YOLO('yolov8n.pt')

            self.model_loaded = True
            logger.info(f"✅ Modelo YOLOv8 cargado exitosamente")

        except ImportError:
            logger.error("❌ Ultralytics no instalado. Ejecuta: pip install ultralytics")
            self.model_loaded = False
        except Exception as e:
            logger.error(f"❌ Error al cargar modelo YOLO: {e}")
            self.model_loaded = False

    def is_available(self) -> bool:
        """Verificar si el detector está disponible"""
        return self.model_loaded and self.model is not None

    def detect_and_crop(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Detectar y recortar placa desde imagen

        Args:
            image: Imagen completa (BGR)

        Returns:
            ROI de la placa recortada o None
        """
        if not self.is_available():
            logger.warning("⚠️ YOLO no disponible, saltando detección")
            return None

        try:
            logger.info("🔍 Iniciando detección con YOLOv8...")

            # Ejecutar inferencia
            results = self.model(image, conf=self.confidence, verbose=False)

            if not results or len(results) == 0:
                logger.warning("⚠️ YOLO no retornó resultados")
                return None

            # Obtener detecciones
            detections = results[0].boxes

            if detections is None or len(detections) == 0:
                logger.warning("⚠️ No se detectaron objetos")
                return None

            logger.info(f"📊 YOLO detectó {len(detections)} objeto(s)")

            # Seleccionar mejor detección
            best_box = self._select_best_detection(detections, image.shape)

            if best_box is None:
                logger.warning("⚠️ No se encontró detección válida de placa")
                return None

            x, y, w, h, conf = best_box
            logger.info(f"✅ Placa detectada: {w}x{h} en ({x},{y}) con confianza {conf:.1f}%")

            # Validar que las coordenadas sean válidas
            img_h, img_w = image.shape[:2]

            if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
                logger.error(f"❌ Coordenadas fuera de límites: x={x}, y={y}, w={w}, h={h}, imagen={img_w}x{img_h}")
                return None

            # IMPORTANTE: Expandir el bounding box
            padding_x = int(w * 0.1)
            padding_y = int(h * 0.15)

            x_expanded = max(0, x - padding_x)
            y_expanded = max(0, y - padding_y)
            w_expanded = min(img_w - x_expanded, w + 2 * padding_x)
            h_expanded = min(img_h - y_expanded, h + 2 * padding_y)

            logger.info(f"📏 Expandiendo: ({x},{y},{w},{h}) → ({x_expanded},{y_expanded},{w_expanded},{h_expanded})")

            # Recortar región EXPANDIDA
            plate_roi = image[y_expanded:y_expanded+h_expanded, x_expanded:x_expanded+w_expanded]

            # Validar que el recorte no esté vacío
            if plate_roi.size == 0 or plate_roi.shape[0] == 0 or plate_roi.shape[1] == 0:
                logger.error(f"❌ ROI vacío después del recorte: {plate_roi.shape}")
                return None

            logger.info(f"✂️ ROI recortado exitosamente: {plate_roi.shape}")

            # Validar que el recorte sea válido
            if plate_roi.size == 0:
                logger.error("❌ ROI vacío después del recorte")
                return None

            logger.info(f"✂️ ROI recortado: {plate_roi.shape}")

            # Guardar imagen de debug si está configurado
            self._save_debug_image(plate_roi)

            return plate_roi

        except Exception as e:
            logger.error(f"❌ Error en detección YOLO: {e}", exc_info=True)
            return None

    def _select_best_detection(
        self,
        detections,
        image_shape: Tuple[int, int, int]
    ) -> Optional[Tuple[int, int, int, int, float]]:
        """
        Seleccionar la mejor detección de placa

        Returns:
            Tupla (x, y, w, h, confidence) o None
        """
        candidates = []

        for det in detections:
            # Obtener coordenadas y confianza
            box = det.xyxy[0].cpu().numpy()  # [x1, y1, x2, y2]
            conf = float(det.conf[0].cpu().numpy())

            x1, y1, x2, y2 = map(int, box)
            w = x2 - x1
            h = y2 - y1

            # Validar dimensiones mínimas (más permisivo)
            if w < 30 or h < 15:
                logger.debug(f"⏭️ Detección muy pequeña: {w}x{h}")
                continue

            # Validar aspect ratio (placas ~3:1, pero más permisivo)
            aspect_ratio = w / h if h > 0 else 0
            if aspect_ratio < 1.0 or aspect_ratio > 8.0:
                logger.debug(f"⏭️ Aspect ratio inválido: {aspect_ratio:.2f}")
                continue

            logger.info(f"✅ Candidato válido: {w}x{h}, ratio={aspect_ratio:.2f}, conf={conf*100:.1f}%")

            # Calcular score compuesto
            area = w * h
            image_area = image_shape[0] * image_shape[1]
            relative_size = area / image_area

            # Penalizar detecciones muy grandes o muy pequeñas
            size_score = 1.0
            if relative_size > 0.5:
                size_score = 0.5
            elif relative_size < 0.01:
                size_score = 0.7

            composite_score = conf * size_score

            candidates.append({
                'box': (x1, y1, w, h),
                'confidence': conf * 100,  # Convertir a porcentaje
                'score': composite_score
            })

        if not candidates:
            logger.warning("⚠️ No hay candidatos válidos después del filtrado")
            return None

        # Ordenar por score
        candidates.sort(key=lambda x: x['score'], reverse=True)

        best = candidates[0]
        x, y, w, h = best['box']

        logger.info(f"🎯 Mejor candidato: score={best['score']:.3f}, conf={best['confidence']:.1f}%")

        return (x, y, w, h, best['confidence'])

    def _save_debug_image(self, plate_roi: np.ndarray):
        """Guardar imagen de debug si está configurado"""
        try:
            debug_dir = Path("./debug_output")
            debug_dir.mkdir(exist_ok=True)

            # Guardar imagen original recortada
            output_path = debug_dir / "detected_plate_final.jpg"
            success = cv2.imwrite(str(output_path), plate_roi)

            if success:
                logger.info(f"💾 ROI guardado: {output_path} ({plate_roi.shape[1]}x{plate_roi.shape[0]})")
            else:
                logger.error(f"❌ Error al guardar ROI")

            # Guardar versión redimensionada
            h, w = plate_roi.shape[:2]
            if h < 100 or w < 300:
                scale = max(100 / h, 300 / w, 3.0)
                new_w = int(w * scale)
                new_h = int(h * scale)
                resized = cv2.resize(plate_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

                resized_path = debug_dir / "detected_plate_resized.jpg"
                cv2.imwrite(str(resized_path), resized)
                logger.info(f"💾 Resized guardado: {resized_path} ({new_w}x{new_h})")

        except Exception as e:
            logger.error(f"❌ Error guardando debug: {e}", exc_info=True)

    def _save_bbox_visualization(self, image: np.ndarray, x: int, y: int, w: int, h: int):
        """Guardar imagen con el bounding box dibujado"""
        try:
            debug_dir = Path("./debug_output")
            debug_dir.mkdir(exist_ok=True)

            # Copiar imagen
            img_with_box = image.copy()

            # Dibujar rectángulo verde
            cv2.rectangle(img_with_box, (x, y), (x + w, y + h), (0, 255, 0), 3)

            # Agregar texto
            text = f"{w}x{h}"
            cv2.putText(img_with_box, text, (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Guardar
            bbox_path = debug_dir / "detected_with_bbox.jpg"
            cv2.imwrite(str(bbox_path), img_with_box)
            logger.info(f"💾 Bbox visualization guardada: {bbox_path}")

        except Exception as e:
            logger.warning(f"⚠️ No se pudo guardar visualización: {e}")

    def get_model_info(self) -> dict:
        """Obtener información del modelo"""
        return {
            "loaded": self.model_loaded,
            "model_path": str(self.model_path),
            "confidence_threshold": self.confidence,
            "model_type": "YOLOv8" if self.model_loaded else None
        }