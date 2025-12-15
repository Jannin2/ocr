// backend-api/internal/utils/validators.go

package utils

import (
	"regexp"
	"strings"
)

var PLACA_REGEX = regexp.MustCompile("^[A-Z]{3}[0-9]{3}$")

func IsValidPlateFormat(plate string) bool {
	if plate == "" {
		return false
	}
	upperPlate := strings.ToUpper(plate)
	return PLACA_REGEX.MatchString(upperPlate)
}


func IsValidCode(code string) bool {
	if code == "" {
		return false
	}
	return len(code) > 0 && len(code) <= 10
}
