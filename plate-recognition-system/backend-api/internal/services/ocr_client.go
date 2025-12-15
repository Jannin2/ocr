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
    "time"

    "plate-recognition-system/backend-api/internal/config"
)


type OCRDataResponse struct {
    PlateText      string  `json:"plate_text"`
    Confidence     float64 `json:"confidence"`
    IsValidFormat  bool    `json:"is_valid_format"`
    ProcessingTime float64 `json:"processing_time"`
    OriginalText   string  `json:"original_text"`
}

type OCRServiceResponse struct {
    Success    bool            `json:"success"`
    StatusCode int             `json:"status_code"`
    Message    string          `json:"message"`
    Data       OCRDataResponse `json:"data"`
    Error      interface{}     `json:"error"`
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
    log.Println("Iniciando solicitud al OCR Service...")

    var b bytes.Buffer
    writer := multipart.NewWriter(&b)

    part, err := writer.CreateFormFile("file", "image.jpg")
    if err != nil {
       return nil, fmt.Errorf("error al crear form file: %w", err)
    }
    _, err = part.Write(imageBytes)
    if err != nil {
       return nil, fmt.Errorf("error al escribir bytes de imagen: %w", err)
    }
    writer.Close()

    url := c.baseURL + "/api/v1/ocr/detect/"
    req, err := http.NewRequest("POST", url, &b)
    if err != nil {
       return nil, fmt.Errorf("error al crear solicitud HTTP: %w", err)
    }
    req.Header.Set("Content-Type", writer.FormDataContentType())

    resp, err := c.httpClient.Do(req)
    if err != nil {
       return nil, fmt.Errorf("error al enviar solicitud a OCR: %w", err)
    }
    defer resp.Body.Close()

    body, err := io.ReadAll(resp.Body)
    if err != nil {
       return nil, fmt.Errorf("error al leer respuesta de OCR: %w", err)
    }

    if resp.StatusCode != http.StatusOK {
       log.Printf("OCR Service devolvió código de error %d. Cuerpo: %s", resp.StatusCode, string(body))

       const ocrInvalidError = "el servicio OCR no pudo reconocer una placa válida"

       if resp.StatusCode == http.StatusNotFound || resp.StatusCode == http.StatusBadRequest {

          var fastAPIError FastAPIErrorResponse
          if err := json.Unmarshal(body, &fastAPIError); err == nil {
             log.Printf("Detalle del error de OCR: %s", fastAPIError.Detail)
          }

          return nil, errors.New(ocrInvalidError)
       }

       return nil, fmt.Errorf("error interno del servicio OCR (código %d)", resp.StatusCode)
    }


    var ocrResp OCRServiceResponse
    if err := json.Unmarshal(body, &ocrResp); err != nil {
       return nil, fmt.Errorf("error al decodificar respuesta exitosa de OCR: %w", err)
    }

    if !ocrResp.Success {
       log.Printf("OCR Service devolvió 200 OK pero success=false. Mensaje: %s", ocrResp.Message)
       return nil, errors.New("reconocimiento OCR fallido aunque el estado fue 200 OK")
    }

    log.Printf("OCR exitoso. Placa detectada: %s, Confianza: %.1f%%", ocrResp.Data.PlateText, ocrResp.Data.Confidence)
    return &ocrResp.Data, nil
}