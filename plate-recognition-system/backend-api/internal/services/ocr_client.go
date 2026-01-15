package services

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"mime/multipart"
	"net/http"
	"net/textproto"
	"time"

	"plate-recognition-system/backend-api/internal/config"
)

type OCRDataResponse struct {
	PlateText      string  `json:"plate_text"`
	Confidence     float64 `json:"confidence"`
	IsValidFormat  bool    `json:"is_valid_format"`
	ProcessingTime float64 `json:"processing_time"`
	OriginalText   string  `json:"original_text"`
	Method         string  `json:"method,omitempty"`
}

type OCRServiceResponse struct {
	Success bool            `json:"success"`
	Message string          `json:"message"`
	Data    OCRDataResponse `json:"data,omitempty"`
	Error   interface{}     `json:"error,omitempty"`
}

type FastAPIErrorResponse struct {
	Detail string `json:"detail"`
}

type OCRClient interface {
	DetectPlate(imageBytes []byte) (*OCRDataResponse, error)
}

type ocrClient struct {
	baseURL    string
	httpClient *http.Client
}

func NewOCRClient(cfg *config.Config) OCRClient {
	return &ocrClient{
		baseURL: cfg.OCRServiceURL,
		httpClient: &http.Client{
			Timeout: 60 * time.Second,
		},
	}
}

func (c *ocrClient) DetectPlate(imageBytes []byte) (*OCRDataResponse, error) {
	log.Println("🔄 Iniciando solicitud al OCR Service...")
	log.Printf("📦 Tamaño de imagen: %d bytes", len(imageBytes))

	// Validar que imageBytes no esté vacío
	if len(imageBytes) == 0 {
		return nil, errors.New("imageBytes está vacío")
	}

	// Crear buffer para multipart
	var requestBody bytes.Buffer
	writer := multipart.NewWriter(&requestBody)

	// Crear el campo 'file' con el nombre correcto y mime type
	part, err := writer.CreateFormFile("file", "plate.jpg")
	if err != nil {
		return nil, fmt.Errorf("error al crear form file: %w", err)
	}

	// Escribir los bytes de la imagen
	written, err := part.Write(imageBytes)
	if err != nil {
		return nil, fmt.Errorf("error al escribir bytes de imagen: %w", err)
	}
	log.Printf("✍️ Bytes escritos en multipart: %d", written)

	// IMPORTANTE: Cerrar el writer antes de enviar
	contentType := writer.FormDataContentType()
	err = writer.Close()
	if err != nil {
		return nil, fmt.Errorf("error al cerrar writer: %w", err)
	}

	log.Printf("📝 Content-Type: %s", contentType)
	log.Printf("📏 Tamaño total del request body: %d bytes", requestBody.Len())

	// Construir URL
	url := c.baseURL + "/api/v1/ocr/detect/"
	log.Printf("🌐 URL destino: %s", url)

	// Crear request
	req, err := http.NewRequest("POST", url, &requestBody)
	if err != nil {
		return nil, fmt.Errorf("error al crear solicitud HTTP: %w", err)
	}

	// Headers importantes
	req.Header.Set("Content-Type", contentType)
	req.Header.Set("Accept", "application/json")

	// Log de headers
	log.Println("📋 Headers enviados:")
	for k, v := range req.Header {
		log.Printf("  %s: %v", k, v)
	}

	// Enviar request
	log.Println("📤 Enviando request al OCR Service...")
	resp, err := c.httpClient.Do(req)
	if err != nil {
		return nil, fmt.Errorf("error al enviar solicitud a OCR: %w", err)
	}
	defer resp.Body.Close()

	log.Printf("📥 Respuesta recibida: Status %d", resp.StatusCode)

	// Leer cuerpo de la respuesta
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("error al leer respuesta de OCR: %w", err)
	}

	log.Printf("📄 Body de respuesta: %s", string(body))

	// Manejar errores HTTP
	if resp.StatusCode != http.StatusOK {
		log.Printf("❌ OCR Service devolvió código de error %d", resp.StatusCode)

		const ocrInvalidError = "el servicio OCR no pudo reconocer una placa válida"

		// Intentar parsear error de FastAPI
		var fastAPIError FastAPIErrorResponse
		if err := json.Unmarshal(body, &fastAPIError); err == nil && fastAPIError.Detail != "" {
			log.Printf("💬 Detalle del error: %s", fastAPIError.Detail)

			// Si el error es sobre formato de imagen, retornar error específico
			if resp.StatusCode == http.StatusBadRequest {
				return nil, fmt.Errorf("error de formato: %s", fastAPIError.Detail)
			}
		}

		if resp.StatusCode == http.StatusNotFound || resp.StatusCode == http.StatusBadRequest {
			return nil, errors.New(ocrInvalidError)
		}

		return nil, fmt.Errorf("error interno del servicio OCR (código %d): %s", resp.StatusCode, string(body))
	}

	// Parsear respuesta exitosa
	var ocrResp OCRServiceResponse
	if err := json.Unmarshal(body, &ocrResp); err != nil {
		log.Printf("❌ Error al parsear JSON: %v", err)
		log.Printf("📄 JSON recibido: %s", string(body))
		return nil, fmt.Errorf("error al decodificar respuesta de OCR: %w", err)
	}

	if !ocrResp.Success {
		log.Printf("⚠️ OCR Service retornó success=false. Mensaje: %s", ocrResp.Message)
		return nil, fmt.Errorf("OCR falló: %s", ocrResp.Message)
	}

	log.Printf("✅ OCR exitoso! Placa: %s, Confianza: %.1f%%, Método: %s",
		ocrResp.Data.PlateText,
		ocrResp.Data.Confidence,
		ocrResp.Data.Method)

	return &ocrResp.Data, nil
}