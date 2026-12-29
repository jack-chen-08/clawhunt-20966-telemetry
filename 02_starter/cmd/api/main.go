// Command api runs the telemetry normalization microservice.
//
// It exposes an HTTP API that ingests device telemetry from three client
// platforms (desktop / mobile / embedded), each of which sends a differently
// shaped payload, and adapts every payload into one canonical record before
// storing and serving it. This is the "cross-platform adaptation" (跨端适配)
// behaviour under test.
package main

import (
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"

	"telemetry/internal/telemetry"
)

func main() {
	port := flag.Int("port", 8080, "listen port on 127.0.0.1")
	flag.Parse()

	store := telemetry.NewStore()
	h := telemetry.NewHandler(store)

	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", h.Healthz)
	mux.HandleFunc("/v1/ingest", h.Ingest)
	mux.HandleFunc("/v1/devices", h.ListDevices)
	mux.HandleFunc("/v1/devices/", h.GetDevice)

	addr := fmt.Sprintf("127.0.0.1:%d", *port)
	log.Printf("telemetry listening on %s", addr)
	if err := http.ListenAndServe(addr, mux); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
