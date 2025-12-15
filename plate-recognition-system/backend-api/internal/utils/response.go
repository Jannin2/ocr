
package utils

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

type APIResponse struct {
	Success bool        `json:"success"`
	Message string      `json:"message"`
	Data    interface{} `json:"data,omitempty"`
	Error   interface{} `json:"error,omitempty"`
}

func SendResponse(c *gin.Context, httpStatus int, success bool, message string, data interface{}, err interface{}) {
	c.JSON(httpStatus, APIResponse{
		Success: success,
		Message: message,
		Data:    data,
		Error:   err,
	})
}

func SendSuccess(c *gin.Context, httpStatus int, message string, data interface{}) {
	SendResponse(c, httpStatus, true, message, data, nil)
}

func SendError(c *gin.Context, httpStatus int, message string, details interface{}) {
	SendResponse(c, httpStatus, false, message, nil, details)
}

func InternalServerError(c *gin.Context, err error) {
	SendError(c, http.StatusInternalServerError, "Ocurrió un error inesperado en el servidor.", err.Error())
}

func BadRequestError(c *gin.Context, message string) {
	SendError(c, http.StatusBadRequest, message, nil)
}

func NotFoundError(c *gin.Context, message string) {
	SendError(c, http.StatusNotFound, message, nil)
}
