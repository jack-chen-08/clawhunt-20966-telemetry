package telemetry

import (
	"sort"
	"sync"
)

// Record is the canonical, platform-independent shape of a device telemetry
// sample after cross-platform adaptation. Every ingested payload, regardless
// of its source platform, is normalized into exactly this shape.
type Record struct {
	DeviceID   string  `json:"device_id"`
	Platform   string  `json:"platform"`
	TS         int64   `json:"ts"`
	CpuTempC   float64 `json:"cpu_temp_c"` // always Celsius
	BatteryPct int     `json:"battery_pct"` // 0..100, 0 means absent
	ScreenW    int     `json:"screen_w"`    // 0 means absent
	ScreenH    int     `json:"screen_h"`    // 0 means absent
	Network    string  `json:"network"`     // "" means absent
}

// Store is an in-memory, concurrency-safe key/value store keyed by device id.
type Store struct {
	mu   sync.RWMutex
	recs map[string]Record
}

func NewStore() *Store {
	return &Store{recs: make(map[string]Record)}
}

func (s *Store) Put(r Record) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.recs[r.DeviceID] = r
}

func (s *Store) Get(id string) (Record, bool) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	r, ok := s.recs[id]
	return r, ok
}

// List returns all records ordered by device id.
func (s *Store) List() []Record {
	s.mu.RLock()
	defer s.mu.RUnlock()
	out := make([]Record, 0, len(s.recs))
	for _, r := range s.recs {
		out = append(out, r)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].DeviceID < out[j].DeviceID })
	return out
}
