# 🏛️ Arquitectura del Sistema

El sistema de consulta de infracciones vehiculares está diseñado bajo un modelo de **Microservicios** orquestado por **Docker Compose**, siguiendo el patrón **Cliente-Servidor** y una división lógica de **Modelo-Vista-Controlador (MVC)**.

## 1. Componentes Principales

| Capa | Componente | Tecnología | Rol Principal |
| :--- | :--- | :--- | :--- |
| **Vista** | Aplicación Móvil | Flutter (Dart) | Interfaz de usuario, captura de imágenes, visualización de resultados. |
| **Controlador** | Backend API | Go (Gin) | Puerta de enlace (API Gateway), coordinación de servicios, lógica de negocio central, respuesta a la App. |
| **Modelo (Proceso)** | OCR Service | Python (FastAPI, YOLOv8, Tesseract) | Detección de placas, reconocimiento óptico de caracteres (OCR) y pre/posprocesamiento de imágenes. |
| **Modelo (Datos)** | Base de Datos | MongoDB | Almacenamiento de vehículos e historial de infracciones (NoSQL). |

## 2. Flujo de Consulta (Secuencia)

El proceso completo, desde que el usuario toma la foto hasta que ve el resultado, sigue esta secuencia:

1.  **Flutter App (Vista):** El usuario toma o selecciona una foto de la placa y la envía como `multipart/form-data` al Backend API de Go.
2.  **Go Backend (Controlador):** Recibe la imagen y la reenvía como solicitud HTTP al servicio OCR.
3.  **Python OCR Service (Modelo):**
    a. Preprocesa la imagen.
    b. Utiliza **YOLOv8** para detectar y recortar la placa (ROI).
    c. Aplica **Tesseract OCR** sobre el recorte para obtener el texto de la placa (e.g., "CON456").
    d. Devuelve el texto reconocido al Backend de Go.
4.  **Go Backend (Controlador):**
    a. Recibe la placa de texto.
    b. Consulta la base de datos **MongoDB** usando la placa como clave.
    c. Recibe los detalles del vehículo y su lista de infracciones.
    d. Formatea la respuesta estandarizada (JSON) y la envía de vuelta a la App de Flutter.
5.  **Flutter App (Vista):** Deserializa el JSON y muestra los detalles del vehículo y la lista de infracciones.



## 3. Contenedorización

Todos los servicios están contenidos en Docker para asegurar un entorno de desarrollo, prueba y despliegue consistente. `docker-compose.yml` define los tres servicios (`mongodb`, `ocr-service`, `backend-api`) y los conecta a una red interna de Docker.