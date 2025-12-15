

echo "🐳 Levantando todos los servicios (MongoDB, OCR, Backend API)..."


docker compose down


docker compose up --build -d

if [ $? -eq 0 ]; then
    echo "✅ Servicios levantados exitosamente."
    echo "URLs:"
    echo " - Backend API (Go): http://localhost:8080"
    echo " - Servicio OCR (Python): http://localhost:8000"
    echo " - Base de Datos (Mongo): localhost:27017"
    echo ""
    echo "Para ver logs en tiempo real, usa: docker compose logs -f"
else
    echo "❌ Error al levantar los servicios. Revisa los logs de Docker."
fi