
FROM golang:1.21-alpine AS builder
RUN apk update && apk add --no-cache git
WORKDIR /app

COPY go.mod go.sum ./

RUN GOPROXY=direct go mod download

COPY . .

RUN go build -o /app/api ./cmd/api

FROM alpine:latest

RUN apk --no-cache add ca-certificates

WORKDIR /root/

COPY --from=builder /app/api .

EXPOSE 8080

CMD ["./api"]