

echo "🚀 Iniciando configuración de 'plate-recognition-system'..."

# --- 1. CONFIGURACIÓN DEL SERVICIO OCR (PYTHON) ---
echo "⚙️ Configurando servicio OCR..."
cd ocr-service || { echo "Error: No se encontró la carpeta ocr-service."; exit 1; }


echo "Instalando dependencias de Python..."
pip install -r requirements.txt


MODEL_PATH="models/yolov8n.pt"
MODEL_URL="https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt"

if [ ! -f "$MODEL_PATH" ]; then
    echo "Descargando modelo YOLOv8n.pt (aprox. 6.2MB)..."
    mkdir -p models
    curl -L -o "$MODEL_PATH" "$MODEL_URL"
    if [ $? -ne 0 ]; then
        echo "⚠️ Advertencia: No se pudo descargar el modelo YOLOv8n. El servicio OCR podría fallar."
    fi
else
    echo "Modelo YOLOv8n.pt ya existe."
fi

cd ..
echo "⚙️ Configurando Backend API de Go..."
cd backend-api || { echo "Error: No se encontró la carpeta backend-api."; exit 1; }
echo "Descargando módulos Go..."
go mod tidy
cd ..


echo "⚙️ Configurando App Móvil de Flutter..."
cd mobile-app || { echo "Error: No se encontró la carpeta mobile-app."; exit 1; }
echo "Obteniendo paquetes Flutter..."
flutter pub get
cd ..

echo "✅ Configuración inicial completada. Listo para levantar con Docker."