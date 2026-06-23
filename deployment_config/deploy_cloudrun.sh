#!/bin/bash
# ============================================================
# A.2 Deployment Cloud Run — Deploy per Service
# ============================================================

PROJECT=skripsi-microservices
REGION=asia-southeast2
REGISTRY=asia-southeast2-docker.pkg.dev/$PROJECT/microservices

# Deploy setiap microservice ke Cloud Run
SERVICES=(frontend cartservice productcatalogservice checkoutservice
  currencyservice shippingservice paymentservice emailservice
  adservice recommendationservice)

for svc in "${SERVICES[@]}"; do
  gcloud run deploy $svc \
    --image=$REGISTRY/$svc:latest \
    --region=$REGION \
    --platform=managed \
    --min-instances=1 \
    --allow-unauthenticated \
    --project=$PROJECT
done

# Set min-instances=0 untuk cold start testing
for svc in "${SERVICES[@]}"; do
  gcloud run services update $svc \
    --min-instances=0 \
    --region=$REGION \
    --project=$PROJECT
done

# Kembalikan min-instances=1 setelah cold start testing
for svc in "${SERVICES[@]}"; do
  gcloud run services update $svc \
    --min-instances=1 \
    --region=$REGION \
    --project=$PROJECT
done
