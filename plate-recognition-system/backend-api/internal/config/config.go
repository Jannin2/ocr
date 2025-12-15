
package config

import (
	"log"
	"os"
)

type Config struct {

	AppPort string
	Debug   bool


	MongoURI    string
	MongoDBName string


	OCRServiceURL string
}

func LoadConfig() *Config {
	cfg := &Config{
		AppPort:       os.Getenv("APP_PORT"),
		MongoURI:      os.Getenv("MONGO_URI"),
		MongoDBName:   os.Getenv("MONGO_DB_NAME"),
		OCRServiceURL: os.Getenv("OCR_SERVICE_URL"),
	}

	if cfg.AppPort == "" {
		cfg.AppPort = "8080"
	}
	if cfg.MongoURI == "" {
		cfg.MongoURI = "mongodb://mongodb:27017"
	}
	if cfg.MongoDBName == "" {
		cfg.MongoDBName = "infracciones_db"
	}
	if cfg.OCRServiceURL == "" {
		cfg.OCRServiceURL = "http://ocr-service:8000"
	}

	cfg.Debug = os.Getenv("DEBUG") == "true"

	log.Printf("Configuración cargada: Puerto=%s, DB=%s, OCR_URL=%s", cfg.AppPort, cfg.MongoDBName, cfg.OCRServiceURL)

	return cfg
}
