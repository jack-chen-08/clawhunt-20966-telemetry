package telemetry

import (
	"errors"
)

var (
	ErrUnknownPlatform = errors.New("unknown platform")
	ErrBadResolution   = errors.New("bad resolution")
	ErrBadBattery      = errors.New("battery out of range")
)

// IngestReq is the raw payload sent by a client of one of the three
// platforms. Field names and units are deliberately heterogeneous across
// platforms: desktop reports Celsius (temp), mobile reports Fahrenheit
// (tempF) plus a 0..1 battery ratio (batt), embedded reports Kelvin (tempK)
// plus a raw ADC count (adc) that is not part of the canonical record.
type IngestReq struct {
	Platform string  `json:"platform"`
	ID       string  `json:"id"`
	Temp     float64 `json:"temp"`
	TempF    float64 `json:"tempF"`
	TempK    float64 `json:"tempK"`
	Res      string  `json:"res"`
	Net      string  `json:"net"`
	Batt     float64 `json:"batt"`
	ADC      int     `json:"adc"`
	TS       int64   `json:"ts"`
}

// Normalize adapts a platform-specific payload into the canonical Record.
func Normalize(req IngestReq) (Record, error) {
	switch req.Platform {
	case "desktop", "mobile", "embedded":
		return Record{DeviceID: req.ID, Platform: req.Platform, TS: req.TS}, nil
	default:
		return Record{}, ErrUnknownPlatform
	}
}
