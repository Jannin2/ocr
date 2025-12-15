
package repository

import (
	"context"
	"log"
	"time"

	"plate-recognition-system/backend-api/internal/models"

	"go.mongodb.org/mongo-driver/bson"
	"go.mongodb.org/mongo-driver/mongo"
)

type VehicleRepository interface {
	FindByPlate(ctx context.Context, plate string) (*models.Vehicle, error)

}

type vehicleRepository struct {
	collection *mongo.Collection
}

func NewVehicleRepository(db *mongo.Database) VehicleRepository {
	return &vehicleRepository{
		collection: db.Collection("vehicles"),
	}
}

func (r *vehicleRepository) FindByPlate(ctx context.Context, plate string) (*models.Vehicle, error) {
	ctx, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()

	var vehicle models.Vehicle
	filter := bson.M{"plate": plate}

	err := r.collection.FindOne(ctx, filter).Decode(&vehicle)

	if err != nil {
		if err == mongo.ErrNoDocuments {
			log.Printf("Vehículo con placa %s no encontrado.", plate)
			return nil, nil // Retorna nil, nil si no hay documentos
		}
		log.Printf("Error en FindByPlate: %v", err)
		return nil, err
	}

	log.Printf("Vehículo con placa %s encontrado. Total infracciones: %d", plate, len(vehicle.Infractions))
	return &vehicle, nil
}
