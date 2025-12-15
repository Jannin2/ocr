from fastapi import APIRouter, UploadFile, File, HTTPException, status
from loguru import logger
from time import time
from ..models.response import OCRResponse
from ..models.schemas import OCRResultData
from ..config import settings
from ..utils.image_utils import bytes_to_cv2
from ..services.detector import PlateDetector
from ..services.preprocessor import ImagePreprocessor
from ..services.ocr_engine import OCREngine
from ..services.postprocessor import TextPostprocessor

router = APIRouter()

detector = PlateDetector()
preprocessor = ImagePreprocessor()
ocr_engine = OCREngine(config=settings.TESSERACT_CONFIG)
postprocessor = TextPostprocessor()


@router.post("/", response_model=OCRResponse, tags=["OCR"])
async def detect_plate_and_ocr(file: UploadFile = File(..., description="Imagen vehicular para detección de placa.")):

    start_time = time()

    if file.size > settings.MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Imagen demasiado grande. Máximo permitido: {settings.MAX_IMAGE_SIZE / 1024 / 1024:.1f} MB"
        )

    image_bytes = await file.read()
    image_np = bytes_to_cv2(image_bytes)

    if image_np is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error al decodificar la imagen. Asegúrese de que sea un formato válido."
        )

    try:
        cropped_plate_image, detections = detector.detect_and_crop_plate(image_np)

        if cropped_plate_image is None:
             raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se pudo detectar ninguna placa vehicular en la imagen."
            )

        deskewed_image = preprocessor.deskew(cropped_plate_image)
        preprocessed_image = preprocessor.preprocess(deskewed_image)

        raw_text, confidence, config_used = ocr_engine.read_plate_multiple_configs(preprocessed_image)

        corrected_text, adjusted_confidence, is_valid = postprocessor.process(raw_text, confidence)


        if adjusted_confidence < settings.MIN_CONFIDENCE:
            logger.warning(f"Baja confianza ({adjusted_confidence:.1f}%) en el resultado: {corrected_text}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"OCR no logró una confianza aceptable. Confianza: {adjusted_confidence:.1f}%."
            )

        if not is_valid:
            logger.warning(f"Formato no válido para el resultado: {corrected_text}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Placa detectada ({corrected_text}) no cumple con el formato estándar."
            )

        processing_time = time() - start_time
        message = "Placa reconocida exitosamente y validada."

        result_data = OCRResultData(
            plate_text=corrected_text,
            confidence=adjusted_confidence,
            is_valid_format=is_valid,
            processing_time=processing_time,
            detections=detections,
            original_text=raw_text
        )

        logger.info(f"Procesamiento finalizado en {processing_time:.2f}s para placa: {corrected_text}")

        return OCRResponse(
            success=True,
            status_code=status.HTTP_200_OK,
            message=message,
            data=result_data
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error inesperado en el procesamiento OCR: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor durante el procesamiento: {type(e).__name__}"
        )