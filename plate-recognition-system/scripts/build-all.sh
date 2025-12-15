

echo "🏗️ Iniciando la construcción de todos los componentes del sistema..."
RESULT=0

echo "🐳 Construyendo imágenes Docker para servicios (Backend API y OCR Service)..."
docker compose build --no-cache
if [ $? -ne 0 ]; then
    echo "❌ Fallo al construir las imágenes de Docker."
    RESULT=1
fi

echo ""
echo "📱 Construyendo la aplicación móvil (Flutter release APK)..."
cd mobile-app || { echo "Error: No se encontró la carpeta mobile-app."; RESULT=1; }

flutter clean


flutter build apk --release
if [ $? -ne 0 ]; then
    echo "❌ Fallo al construir el APK de Flutter."
    RESULT=1
else
    echo "✅ APK de producción construido en: mobile-app/build/app/outputs/flutter-apk/app-release.apk"
fi

cd .. # Volver a la raíz

# --- 3. RESUMEN FINAL ---
if [ $RESULT -eq 0 ]; then
    echo ""
    echo "🎉 Construcción de todos los artefactos finalizada exitosamente."
else
    echo ""
    echo "🚨 La construcción falló en uno o más componentes. Revisa los logs anteriores."
fi

exit $RESULT