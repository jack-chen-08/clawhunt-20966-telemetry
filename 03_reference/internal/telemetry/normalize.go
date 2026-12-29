package telemetry

import (
	"errors"
	"math"
	"strconv"
	"strings"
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

func parseRes(res string) (int, int, error) {
	parts := strings.Split(res, "x")
	if len(parts) != 2 {
		return 0, 0, ErrBadResolution
	}
	w, err1 := strconv.Atoi(strings.TrimSpace(parts[0]))
	h, err2 := strconv.Atoi(strings.TrimSpace(parts[1]))
	if err1 != nil || err2 != nil || w <= 0 || h <= 0 {
		return 0, 0, ErrBadResolution
	}
	return w, h, nil
}

// Normalize adapts a platform-specific payload into the canonical Record.
func Normalize(req IngestReq) (Record, error) {
	r := Record{DeviceID: req.ID, Platform: req.Platform, TS: req.TS}
	switch req.Platform {
	case "desktop":
		r.CpuTempC = req.Temp
		r.Network = req.Net
		w, h, err := parseRes(req.Res)
		if err != nil {
			return Record{}, err
		}
		r.ScreenW, r.ScreenH = w, h
	case "mobile":
		r.CpuTempC = (req.TempF - 32) * 5 / 9
		if req.Batt < 0 || req.Batt > 1 {
			return Record{}, ErrBadBattery
		}
		r.BatteryPct = int(math.Round(req.Batt * 100))
		w, h, err := parseRes(req.Res)
		if err != nil {
			return Record{}, err
		}
		r.ScreenW, r.ScreenH = w, h
	case "embedded":
		r.CpuTempC = req.TempK - 273.15
	default:
		return Record{}, ErrUnknownPlatform
	}
	return r, nil
}
