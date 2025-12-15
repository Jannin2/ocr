package services

import (
    "context"
    "errors"
    "log"
    "plate-recognition-system/backend-api/internal/models"
    "plate-recognition-system/backend-api/internal/repository"
    "strings"
)

type InfractionService interface {
    QueryInfractions(ctx context.Context, imageBytes []byte) (*models.InfractionQueryResult, error)
}

type infractionService struct {
    ocrClient   OCRClient
    vehicleRepo repository.VehicleRepository
}

func NewInfractionService(ocrClient OCRClient, vehicleRepo repository.VehicleRepository) InfractionService {
    return &infractionService{
       ocrClient:   ocrClient,
       vehicleRepo: vehicleRepo,
    }
}

func (s *infractionService) QueryInfractions(ctx context.Context, imageBytes []byte) (*models.InfractionQueryResult, error) {

    ocrResult, err := s.ocrClient.DetectPlate(imageBytes)

    if err != nil {
       log.Printf("Error al detectar placa con OCR: %v", err)

       const ocrInvalidError = "el servicio OCR no pudo reconocer una placa válida"

       if strings.Contains(err.Error(), ocrInvalidError) {
          return nil, errors.New(ocrInvalidError)
       }

       return nil, errors.New("error al procesar imagen para detección de placa")
    }

    plate := strings.ToUpper(ocrResult.PlateText)

    if plate == "" || !ocrResult.IsValidFormat {
       return nil, errors.New("el servicio OCR no pudo reconocer una placa válida")
    }

    vehicle, err := s.vehicleRepo.FindByPlate(ctx, plate)
    if err != nil {
       log.Printf("Error al consultar DB para placa %s: %v", plate, err)
       return nil, errors.New("error al consultar la base de datos de infracciones")
    }

    result := &models.InfractionQueryResult{
       Plate:            plate,
       TotalInfractions: 0,
       Infractions:      []models.Infraction{},
    }

    if vehicle != nil {
       result.VehicleDetails = &struct {
          Model string `json:"model"`
          Brand string `json:"brand"`
          Color string `json:"color"`
       }{
          Model: vehicle.Model,
          Brand: vehicle.Brand,
          Color: vehicle.Color,
       }

       result.Infractions = vehicle.Infractions
       result.TotalInfractions = len(vehicle.Infractions)
    }

    return result, nil
}