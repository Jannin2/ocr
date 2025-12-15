
package models

import "go.mongodb.org/mongo-driver/bson/primitive"

type Vehicle struct {
	ID          primitive.ObjectID `bson:"_id,omitempty" json:"id,omitempty"`
	Plate       string             `bson:"plate" json:"plate" binding:"required"`
	Model       string             `bson:"model" json:"model"`
	Brand       string             `bson:"brand" json:"brand"`
	Color       string             `bson:"color" json:"color"`
	OwnerID     string             `bson:"owner_id" json:"owner_id"`
	Infractions []Infraction       `bson:"infractions" json:"infractions"`
}


type InfractionQueryResult struct {
	Plate          string `json:"plate"`
	VehicleDetails *struct {
		Model string `json:"model"`
		Brand string `json:"brand"`
		Color string `json:"color"`
	} `json:"vehicle_details"`
	TotalInfractions int          `json:"total_infractions"`
	Infractions      []Infraction `json:"infractions"`
}
