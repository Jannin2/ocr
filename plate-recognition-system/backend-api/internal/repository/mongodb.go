

package repository

import (
	"context"
	"log"
	"time"

	"plate-recognition-system/backend-api/internal/config"

	"go.mongodb.org/mongo-driver/mongo"
	"go.mongodb.org/mongo-driver/mongo/options"
)


type MongoClient struct {
	Client   *mongo.Client
	Database *mongo.Database
}

func NewMongoDBClient(cfg *config.Config) *MongoClient {
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	clientOptions := options.Client().ApplyURI(cfg.MongoURI)
	client, err := mongo.Connect(ctx, clientOptions)

	if err != nil {
		log.Fatalf("Error al conectar a MongoDB: %v", err)
	}

	err = client.Ping(ctx, nil)
	if err != nil {
		log.Fatalf("Error al hacer ping a MongoDB: %v", err)
	}

	log.Println("✅ Conexión a MongoDB establecida exitosamente.")

	return &MongoClient{
		Client:   client,
		Database: client.Database(cfg.MongoDBName),
	}
}

func (c *MongoClient) Close() {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := c.Client.Disconnect(ctx); err != nil {
		log.Fatal(err)
	}
	log.Println("❌ Conexión a MongoDB cerrada.")
}
