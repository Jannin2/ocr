

echo "🧪 Iniciando ejecución de todos los tests del sistema..."
RESULT=0

echo "--- 1. Ejecutando tests del OCR Service ---"
cd ocr-service || { echo "Error: No se encontró la carpeta ocr-service."; exit 1; }
pytest
if [ $? -ne 0 ]; then
    echo "❌ Fallo en los tests del OCR Service."
    RESULT=1
fi
cd ..

echo ""
echo "--- 2. Ejecutando tests unitarios del Backend API (Go) ---"
cd backend-api || { echo "Error: No se encontró la carpeta backend-api."; exit 1; }

go test -v ./tests/unit
if [ $? -ne 0 ]; then
    echo "❌ Fallo en los tests unitarios de Go."
    RESULT=1
fi

echo ""
echo "--- 2.1. Ejecutando tests de INTEGRACIÓN (Requiere Docker) ---"
INTEGRATION_TEST=true go test -v ./tests/integration
if [ $? -ne 0 ]; then
    echo "❌ Fallo en los tests de INTEGRACIÓN de Go (revisa si Docker está corriendo)."
    RESULT=1
fi
cd ..

echo ""
echo "--- 3. Ejecutando tests de la App Móvil (Flutter) ---"
cd mobile-app || { echo "Error: No se encontró la carpeta mobile-app."; exit 1; }
flutter test
if [ $? -ne 0 ]; then
    echo "❌ Fallo en los tests de Flutter."
    RESULT=1
fi
cd ..

if [ $RESULT -eq 0 ]; then
    echo ""
    echo "🎉 Todos los tests se ejecutaron exitosamente."
else
    echo ""
    echo "🚨 Algunos tests fallaron. Revisa los logs anteriores."
fi

exit $RESULT