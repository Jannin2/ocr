
package handlers

import (
	"net/http"
	"plate-recognition-system/backend-api/internal/services"
	"plate-recognition-system/backend-api/internal/utils"

	"github.com/gin-gonic/gin"
)

type PlateHandler struct {
	InfractionService services.InfractionService
}

func NewPlateHandler(s services.InfractionService) *PlateHandler {
	return &PlateHandler{InfractionService: s}
}

func (h *PlateHandler) QueryInfractionsByImage(c *gin.Context) {
	file, err := c.FormFile("image")
	if err != nil {
		utils.BadRequestError(c, "No se encontró el archivo 'image' en el formulario.")
		return
	}

	f, err := file.Open()
	if err != nil {
		utils.InternalServerError(c, err)
		return
	}
	defer f.Close()

	imageBytes := make([]byte, file.Size)
	_, err = f.Read(imageBytes)
	if err != nil {
		utils.InternalServerError(c, err)
		return
	}

	result, err := h.InfractionService.QueryInfractions(c.Request.Context(), imageBytes)
	if err != nil {
		if err.Error() == "el servicio OCR no pudo reconocer una placa válida" {
			utils.BadRequestError(c, "No se pudo detectar una placa clara en la imagen.")
			return
		}
		if err.Error() == "error al procesar imagen para detección de placa" {
			utils.InternalServerError(c, err)
			return
		}
		utils.InternalServerError(c, err)
		return
	}

	if result.TotalInfractions > 0 {
		utils.SendSuccess(c, http.StatusOK, "Infracciones encontradas para la placa: "+result.Plate, result)
	} else {
		utils.SendSuccess(c, http.StatusOK, "La placa "+result.Plate+" no tiene infracciones registradas.", result)
	}
}
