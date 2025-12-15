package main

import (
    "log"
    "plate-recognition-system/backend-api/internal/config"
    "plate-recognition-system/backend-api/internal/handlers"
    "plate-recognition-system/backend-api/internal/middleware"
    "plate-recognition-system/backend-api/internal/repository"
    "plate-recognition-system/backend-api/internal/services"

    "github.com/gin-gonic/gin"
)

func main() {
    cfg := config.LoadConfig()

    dbClient := repository.NewMongoDBClient(cfg)
    defer dbClient.Close()

    vehicleRepo := repository.NewVehicleRepository(dbClient.Database)
    ocrClient := services.NewOCRClient(cfg)

    infractionService := services.NewInfractionService(ocrClient, vehicleRepo)

    if !cfg.Debug {
       gin.SetMode(gin.ReleaseMode)
    }
    router := gin.New()

    router.RedirectTrailingSlash = true
    router.RedirectFixedPath = true

    router.Use(middleware.LoggerMiddleware())
    router.Use(middleware.CustomRecoveryMiddleware())
    router.Use(middleware.CORSMiddleware())

    plateHandler := handlers.NewPlateHandler(infractionService)
    infractionHandler := handlers.NewInfractionHandler(infractionService)


    router.GET("/health", handlers.HealthCheckHandler)

    apiV1 := router.Group("/api/v1")
    {
       apiV1.POST("/plates/*action", plateHandler.QueryInfractionsByImage)

       infractionRoutes := apiV1.Group("/infractions")
       {
          infractionRoutes.POST("/", infractionHandler.CreateInfractionHandler)
          infractionRoutes.GET("/:id", infractionHandler.GetInfractionByIDHandler)
       }
    }

    router.NoRoute(func(c *gin.Context) {
       c.JSON(404, gin.H{"error": "Ruta no encontrada. Verifique el método y la URL."})
    })

    log.Printf("🔥 Servidor Go Backend iniciando en el puerto :%s", cfg.AppPort)
    if err := router.Run(":" + cfg.AppPort); err != nil {
       log.Fatalf("El servidor falló al iniciar: %v", err)
    }
}