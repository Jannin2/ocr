
package integration

import (
	"plate-recognition-system/backend-api/internal/config"
	"plate-recognition-system/backend-api/internal/handlers"
	"plate-recognition-system/backend-api/internal/repository"
	"plate-recognition-system/backend-api/internal/services"

	"github.com/gin-gonic/gin"
)

/
func setupIntegrationRouter() *gin.Engine {

	cfg := config.LoadConfig()


	dbClient := repository.NewMongoDBClient(cfg)
	vehicleRepo := repository.NewVehicleRepository(dbClient.Database)
	ocrClient := services.NewOCRClient(cfg)


	infractionService := services.NewInfractionService(ocrClient, vehicleRepo)


	gin.SetMode(gin.TestMode)
	router := gin.New()


	plateHandler := handlers.NewPlateHandler(infractionService)


	v1 := router.Group("/api/v1")
	{
		plateRoutes := v1.Group("/plates")
		{
			plateRoutes.POST("/query", plateHandler.QueryInfractionsByImage)
		}
	}
	return router
}
