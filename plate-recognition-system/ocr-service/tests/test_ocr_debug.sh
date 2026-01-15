#!/bin/bash

echo "=================================================="
echo "🔍 DIAGNÓSTICO DEL SERVICIO OCR"
echo "=================================================="

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Verificar que el contenedor esté corriendo
echo -e "\n${YELLOW}1. Verificando contenedor OCR...${NC}"
if docker ps | grep -q ocr-service; then
    echo -e "${GREEN}✓ Contenedor OCR está corriendo${NC}"
else
    echo -e "${RED}✗ Contenedor OCR NO está corriendo${NC}"
    echo "Iniciando contenedor..."
    docker-compose up -d ocr-service
    sleep 5
fi

# 2. Verificar Tesseract
echo -e "\n${YELLOW}2. Verificando Tesseract...${NC}"
docker exec ocr-service tesseract --version
docker exec ocr-service tesseract --list-langs

# 3. Verificar Python y dependencias
echo -e "\n${YELLOW}3. Verificando dependencias Python...${NC}"
docker exec ocr-service python -c "import pytesseract; print(f'pytesseract: OK')"
docker exec ocr-service python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
docker exec ocr-service python -c "from ultralytics import YOLO; print('YOLO: OK')"

# 4. Health check
echo -e "\n${YELLOW}4. Health check del servicio...${NC}"
HEALTH=$(curl -s http://localhost:8000/health)
echo $HEALTH | python -m json.tool

# 5. Verificar logs recientes
echo -e "\n${YELLOW}5. Logs recientes (últimas 20 líneas)...${NC}"
docker logs --tail 20 ocr-service

# 6. Verificar archivos de debug
echo -e "\n${YELLOW}6. Verificando archivos de debug...${NC}"
docker exec ocr-service ls -lh /app/debug_output/

# 7. Probar OCR con imagen de debug
echo -e "\n${YELLOW}7. Probando OCR con imagen detectada...${NC}"
if docker exec ocr-service test -f /app/debug_output/detected_plate_final.jpg; then
    echo "Imagen encontrada, probando Tesseract..."
    docker exec ocr-service tesseract /app/debug_output/detected_plate_final.jpg stdout --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789
else
    echo -e "${RED}No se encontró imagen de debug${NC}"
fi

# 8. Test con imagen de prueba
echo -e "\n${YELLOW}8. ¿Deseas hacer una prueba con una imagen? (y/n)${NC}"
read -r response
if [[ "$response" == "y" ]]; then
    echo "Ruta de la imagen:"
    read -r image_path

    if [ -f "$image_path" ]; then
        echo "Enviando imagen al servicio OCR..."
        curl -X POST "http://localhost:8000/api/v1/ocr/detect/" \
            -H "accept: application/json" \
            -H "Content-Type: multipart/form-data" \
            -F "file=@${image_path}" | python -m json.tool
    else
        echo -e "${RED}Imagen no encontrada${NC}"
    fi
fi

echo -e "\n${GREEN}=================================================="
echo "✓ Diagnóstico completado"
echo "==================================================${NC}"