"""
Rutas del servicio OCR - VERSIÓN FINAL
"""
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import time
from loguru import logger

from app.services.detector import PlateDetector
from app.services.preprocessor import ImagePreprocessor
from app.services.ocr_engine import OCREngine
from app.services.postprocessor import TextPostprocessor
from app.services.yellow_plate_detector import YellowPlateDetector
from app.config import get_settings

router = APIRouter()
settings = get_settings()

# Inicializar servicios GLOBALES
logger.info("🔧 Inicializando servicios OCR...")
detector = PlateDetector()
preprocessor = ImagePreprocessor()
ocr_engine = OCREngine()
postprocessor = TextPostprocessor()
yellow_detector = YellowPlateDetector()
logger.info("✅ Servicios inicializados")


@router.post("/detect/")
async def detect_plate_and_ocr(file: UploadFile = File(...)):
    """Detectar y leer placa vehicular"""
    start_time = time.time()

    logger.info("="*60)
    logger.info("📸 Nueva petición de detección OCR")
    logger.info("="*60)

    try:
        # 1. VALIDAR ARCHIVO
        if not file:
            raise HTTPException(status_code=400, detail="No se recibió archivo")

        logger.info(f"📦 Archivo: {file.filename}, Type: {file.content_type}")

        # 2. VALIDAR CONTENT-TYPE
        if file.content_type and not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail=f"Debe ser imagen. Recibido: {file.content_type}")

        # 3. LEER CONTENIDO
        contents = await file.read()
        logger.info(f"✅ Leído: {len(contents)} bytes")

        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Archivo vacío")

        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Archivo muy grande (max 10MB)")

        # 4. DECODIFICAR IMAGEN
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(status_code=400, detail="Imagen inválida")

        logger.info(f"✅ Imagen: {image.shape}")

        # 5. VALIDAR DIMENSIONES
        h, w = image.shape[:2]
        if h < 50 or w < 50:
            raise HTTPException(status_code=400, detail=f"Imagen muy pequeña ({w}x{h}). Mínimo: 50x50")

        # 6. PIPELINE DE DETECCIÓN
        logger.info("🔄 Iniciando pipeline OCR...")

        plate_text = ""
        confidence = 0.0
        method_used = "unknown"

        # ESTRATEGIA 1: Detector de placas amarillas
        logger.info("🔍 Estrategia 1: Detector de placas amarillas...")
        yellow_detection = yellow_detector.detect(image)

        if yellow_detection:
            x, y, w, h = yellow_detection
            logger.info(f"✅ Placa amarilla detectada: {w}x{h} at ({x},{y})")

            # Expandir ligeramente
            padding_x = int(w * 0.03)
            padding_y = int(h * 0.05)
            x_exp = max(0, x - padding_x)
            y_exp = max(0, y - padding_y)
            w_exp = min(image.shape[1] - x_exp, w + 2 * padding_x)
            h_exp = min(image.shape[0] - y_exp, h + 2 * padding_y)

            plate_roi = image[y_exp:y_exp+h_exp, x_exp:x_exp+w_exp]

            # Redimensionar
            h_roi, w_roi = plate_roi.shape[:2]
            target_height, target_width = 150, 450

            if h_roi < target_height or w_roi < target_width:
                scale = max(target_height / h_roi, target_width / w_roi)
                new_w, new_h = int(w_roi * scale), int(h_roi * scale)
                plate_roi = cv2.resize(plate_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
                logger.info(f"📏 Yellow ROI redimensionado: {w_roi}x{h_roi} → {new_w}x{new_h}")

            # Guardar
            try:
                cv2.imwrite("debug_output/yellow_roi.jpg", plate_roi)
                logger.info("💾 Yellow ROI guardado")
            except:
                pass

            # OCR
            plate_text, confidence = ocr_engine.read_plate(plate_roi)
            method_used = "yellow_detector"

            if confidence < 60:
                enhanced = preprocessor.enhance_plate_region(plate_roi)
                try:
                    cv2.imwrite("debug_output/yellow_enhanced.jpg", enhanced)
                except:
                    pass
                text2, conf2 = ocr_engine.read_plate(enhanced)
                if conf2 > confidence:
                    plate_text, confidence = text2, conf2
                    method_used = "yellow_detector+preprocess"

        # ESTRATEGIA 2: Detección por contornos (backup)
        if confidence < 60:
            logger.info("🔍 Estrategia 2: Detección por contornos...")
            contour_detection = preprocessor.detect_plate_by_contours(image)

            if contour_detection:
                x, y, w, h = contour_detection
                logger.info(f"✅ Contornos: {w}x{h} at ({x},{y})")

                padding_x = int(w * 0.05)
                padding_y = int(h * 0.1)
                x_exp = max(0, x - padding_x)
                y_exp = max(0, y - padding_y)
                w_exp = min(image.shape[1] - x_exp, w + 2 * padding_x)
                h_exp = min(image.shape[0] - y_exp, h + 2 * padding_y)

                plate_roi = image[y_exp:y_exp+h_exp, x_exp:x_exp+w_exp]

                h_roi, w_roi = plate_roi.shape[:2]
                if h_roi < 150 or w_roi < 450:
                    scale = max(150 / h_roi, 450 / w_roi)
                    new_w, new_h = int(w_roi * scale), int(h_roi * scale)
                    plate_roi = cv2.resize(plate_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

                try:
                    cv2.imwrite("debug_output/contours_roi.jpg", plate_roi)
                except:
                    pass

                text3, conf3 = ocr_engine.read_plate(plate_roi)
                if conf3 > confidence:
                    plate_text, confidence = text3, conf3
                    method_used = "contours"

        # ESTRATEGIA 3: OCR directo (último recurso)
        if confidence < 60:
            logger.info("🔄 Estrategia 3: OCR directo...")
            text4, conf4 = ocr_engine.read_plate(image)
            if conf4 > confidence:
                plate_text, confidence = text4, conf4
                method_used = "direct"

        # 7. POSTPROCESAMIENTO
        if plate_text:
            logger.info(f"📝 Postprocesando: '{plate_text}'")
            corrected, adjusted_conf, is_valid = postprocessor.process(plate_text, confidence)
            plate_text = corrected
            confidence = adjusted_conf
            logger.info(f"✅ Corregido: '{plate_text}' (válido: {is_valid})")

        # 8. TIEMPO
        processing_time = time.time() - start_time

        # 9. VALIDACIÓN
        if not plate_text:
            raise HTTPException(status_code=400, detail="No se detectó texto")

        # 10. RESPUESTA
        logger.info("="*60)
        logger.info(f"✅ ÉXITO: '{plate_text}' ({confidence:.1f}%) en {processing_time:.2f}s")
        logger.info("="*60)

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Placa detectada",
                "data": {
                    "plate_text": plate_text,
                    "confidence": round(confidence, 2),
                    "processing_time": round(processing_time, 3),
                    "method": method_used,
                    "is_valid_format": postprocessor.validate_format(plate_text),
                    "original_text": plate_text
                }
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("="*60)
        logger.error(f"❌ ERROR: {e}", exc_info=True)
        logger.error("="*60)
        raise HTTPException(status_code=500, detail=str(e))