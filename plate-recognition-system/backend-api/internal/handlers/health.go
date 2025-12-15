
package handlers

import (
	"net/http"
	"plate-recognition-system/backend-api/internal/utils"

	"github.com/gin-gonic/gin"
)

func HealthCheckHandler(c *gin.Context) {
	data := gin.H{
		"status":  "UP",
		"service": "Backend API (Go/Gin)",
	}
	utils.SendSuccess(c, http.StatusOK, "Servicio Go Backend en funcionamiento.", data)
}
