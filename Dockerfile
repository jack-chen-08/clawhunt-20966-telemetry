# Build and verify the Go telemetry microservice.
FROM golang:1.21-alpine

# The verifier is Python; install a minimal interpreter alongside Go.
RUN apk add --no-cache python3

WORKDIR /srv

COPY . .

# Stdlib-only, so the service builds offline without module downloads.
RUN chmod -R a+rX /srv

# Entry point: independent verifier (builds the service, boots it, asserts).
CMD ["python3", "04_verifier/run_verifier.py", "--target", "03_reference"]
