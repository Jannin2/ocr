# 📄 Documentación de API REST

Todos los endpoints están prefijados con `/api/v1`.

## Estructura de Respuesta Estándar (Go)

Todas las respuestas exitosas (200) y de error controlado (400, 404) devuelven el siguiente formato JSON:

```json
{
  "success": true,
  "message": "Descripción del resultado",
  "data": { /* ... */ },
  "error": null
}