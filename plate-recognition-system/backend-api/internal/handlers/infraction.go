
package handlers

import (
	"net/http"
	"plate-recognition-system/backend-api/internal/models"
	"plate-recognition-system/backend-api/internal/services"
	"plate-recognition-system/backend-api/internal/utils"

	"github.com/gin-gonic/gin"
)

type InfractionHandler struct {
	InfractionService services.InfractionService
}

func NewInfractionHandler(s services.InfractionService) *InfractionHandler {
	return &InfractionHandler{InfractionService: s}
}

func (h *InfractionHandler) CreateInfractionHandler(c *gin.Context) {
	var infraction models.Infraction

	if err := c.ShouldBindJSON(&infraction); err != nil {
		utils.BadRequestError(c, "Datos de infracción inválidos o faltantes.")
		return
	}



	utils.SendSuccess(c, http.StatusCreated, "Infracción registrada exitosamente (simulado).", infraction)
}

func (h *InfractionHandler) GetInfractionByIDHandler(c *gin.Context) {
	infractionID := c.Param("id")


	utils.SendSuccess(c, http.StatusOK, "Consulta de infracción exitosa (simulada). ID: "+infractionID, nil)
}
