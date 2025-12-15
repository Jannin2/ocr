
package tests

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	"plate-recognition-system/backend-api/internal/handlers"
	"plate-recognition-system/backend-api/internal/utils"

	"github.com/gin-gonic/gin"
	"github.com/stretchr/testify/assert"
)

func SetupRouter() *gin.Engine {
	gin.SetMode(gin.TestMode)
	router := gin.Default()
	router.GET("/health", handlers.HealthCheckHandler)
	return router
}

func TestHealthCheckHandler(t *testing.T) {
	router := SetupRouter()

	w := httptest.NewRecorder()
	req, _ := http.NewRequest("GET", "/health", nil)

	router.ServeHTTP(w, req)


	assert.Equal(t, http.StatusOK, w.Code)

	assert.Equal(t, "application/json; charset=utf-8", w.Header().Get("Content-Type"))

	var response utils.APIResponse
	err := json.Unmarshal(w.Body.Bytes(), &response)

	assert.Nil(t, err)

	assert.True(t, response.Success)
	assert.Equal(t, "Servicio Go Backend en funcionamiento.", response.Message)


	data, ok := response.Data.(map[string]interface{})
	assert.True(t, ok)
	assert.Equal(t, "UP", data["status"])
	assert.Equal(t, "Backend API (Go/Gin)", data["service"])
}
