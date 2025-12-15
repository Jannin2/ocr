# Sistema de Consulta de Infracciones Vehiculares

Aplicación móvil para la consulta de historiales de infracciones mediante reconocimiento automático de placas vehiculares, desarrollado como proyecto de tesis.

## 🏗️ Arquitectura

Este proyecto utiliza una arquitectura de microservicios distribuida:

| Componente | Tecnología | Rol | Acceso Local |
| :--- | :--- | :--- | :--- |
| **Frontend** | Flutter (Dart) | Interfaz Móvil (iOS/Android) | N/A |
| **Backend API** | Go (Gin) | API Gateway y Lógica de Negocio | [http://localhost:8080](http://localhost:8080) |
| **OCR Service** | Python (FastAPI + YOLOv8 + Tesseract) | Reconocimiento de Placas | [http://localhost:8000](http://localhost:8000) |
| **Base de Datos** | MongoDB | Almacenamiento de Vehículos e Infracciones | `localhost:27017` |

## 🚀 Inicio Rápido (Usando Docker)

### Prerrequisitos
1.  **Docker Desktop** (o Docker Engine y Docker Compose).
2.  **Git**.
3.  **Go**, **Python** y **Flutter** (si deseas trabajar en el código de la App).

### 1. Clonar el Repositorio

```bash
git clone <tu-repo-url>
cd plate-recognition-system# ocr
