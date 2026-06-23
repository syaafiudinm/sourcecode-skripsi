#!/bin/bash
# ============================================================
# A.1 Deployment GKE — Setup Cluster dan HPA
# ============================================================

# Membuat GKE Cluster
gcloud container clusters create onlineboutique \
  --project=skripsi-microservices \
  --zone=asia-southeast2-a \
  --machine-type=e2-standard-4 \
  --num-nodes=3

# Mengambil credentials cluster
gcloud container clusters get-credentials onlineboutique \
  --zone=asia-southeast2-a \
  --project=skripsi-microservices

# Deploy Google Online Boutique
kubectl apply -f ./release/kubernetes-manifests.yaml

# Konfigurasi HPA untuk semua deployment
for svc in frontend cartservice productcatalogservice checkoutservice \
  currencyservice shippingservice paymentservice emailservice \
  adservice recommendationservice; do
  kubectl autoscale deployment $svc --cpu-percent=70 --min=1 --max=10
done
