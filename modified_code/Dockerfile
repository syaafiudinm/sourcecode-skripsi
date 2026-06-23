# ============================================================
# B.2 Modifikasi Dockerfile — Penambahan CA Certificates
# File: src/shippingservice/Dockerfile (dan service lain yang pakai scratch)
# ============================================================
#
# Base image scratch tidak memiliki certificate store,
# sehingga perlu menambahkan CA certificates untuk koneksi TLS.
# Tanpa modifikasi ini, service tidak dapat melakukan koneksi
# gRPC-TLS ke service lain di Cloud Run.

FROM golang:1.21 as builder
WORKDIR /app
COPY . .
RUN CGO_ENABLED=0 go build -o /shippingservice .

FROM scratch
# Tambahkan CA certificates agar bisa melakukan koneksi TLS
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder /shippingservice /shippingservice
ENTRYPOINT ["/shippingservice"]
