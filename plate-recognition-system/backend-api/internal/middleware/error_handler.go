
package middleware

import (
	"log"
	"net/http"
	"plate-recognition-system/backend-api/internal/utils"

	"github.com/gin-gonic/gin"
)

func CustomRecoveryMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		defer func() {
			if r := recover(); r != nil {
				log.Printf("ERROR: Panic recuperado durante la solicitud: %v", r)

				c.AbortWithStatus(http.StatusInternalServerError)

				utils.SendError(c,
					http.StatusInternalServerError,
					"El servidor encontró un error interno y no pudo completar la solicitud.",
					gin.H{"detail": "Error irrecuperable en el servidor."},
				)
			}
		}()
		c.Next()
	}
}
