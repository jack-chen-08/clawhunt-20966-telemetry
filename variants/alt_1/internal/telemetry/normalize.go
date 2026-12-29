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

// adapter is the per-platform adaptation strategy. Using a registry of
// adapter functions instead of a switch keeps every platform's rules in its
// own function and makes adding a new platform a one-line registration;
// behaviour is otherwise identical to the switch-based implementation.
type adapter func(IngestReq) (Record, error)

var adapters = map[string]adapter{
	"desktop":  adaptDesktop,
	"mobile":   adaptMobile,
	"embedded": adaptEmbedded,
}

// Normalize adapts a platform-specific payload into the canonical Record.
func Normalize(req IngestReq) (Record, error) {
	ad, ok := adapters[req.Platform]
	if !ok {
		return Record{}, ErrUnknownPlatform
	}
	return ad(req)
}

func adaptDesktop(req IngestReq) (Record, error) {
	r := Record{DeviceID: req.ID, Platform: req.Platform, TS: req.TS}
	r.CpuTempC = req.Temp
	r.Network = req.Net
	w, h, err := parseRes(req.Res)
	if err != nil {
		return Record{}, err
	}
	r.ScreenW, r.ScreenH = w, h
	return r, nil
}

func adaptMobile(req IngestReq) (Record, error) {
	r := Record{DeviceID: req.ID, Platform: req.Platform, TS: req.TS}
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
	return r, nil
}

func adaptEmbedded(req IngestReq) (Record, error) {
	r := Record{DeviceID: req.ID, Platform: req.Platform, TS: req.TS}
	r.CpuTempC = req.TempK - 273.15
	return r, nil
}
