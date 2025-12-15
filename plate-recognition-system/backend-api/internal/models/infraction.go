
package models

import (
	"time"

	"go.mongodb.org/mongo-driver/bson/primitive"
)

type Infraction struct {
	ID      primitive.ObjectID `bson:"_id,omitempty" json:"id,omitempty"`
	Code    string             `bson:"code" json:"code" binding:"required"`
	Date    time.Time          `bson:"date" json:"date" binding:"required"`
	City    string             `bson:"city" json:"city" binding:"required"`
	Details string             `bson:"details" json:"details"`
	Status  string             `bson:"status" json:"status"`
	Amount  float64            `bson:"amount" json:"amount"`
}