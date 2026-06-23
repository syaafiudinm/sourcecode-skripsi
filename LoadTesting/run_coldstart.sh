#!/bin/bash
# ============================================================
# C.4 Perintah Eksekusi Cold Start Testing
# ============================================================
#
# Prasyarat: semua Cloud Run services sudah di-set min-instances=0
# dan sudah idle selama minimal 15-20 menit

CLOUDRUN_HOST="https://frontend-282454297405.asia-southeast2.run.app"

# Run 1 (setelah idle 15-20 menit)
locust -f coldstart_locustfile.py \
  --host=$CLOUDRUN_HOST \
  --users=1 --spawn-rate=1 --run-time=3m --headless --csv=coldstart_run1

echo "Tunggu 15-20 menit untuk scale-down..."
sleep 1200

# Run 2
locust -f coldstart_locustfile.py \
  --host=$CLOUDRUN_HOST \
  --users=1 --spawn-rate=1 --run-time=3m --headless --csv=coldstart_run2

echo "Tunggu 15-20 menit untuk scale-down..."
sleep 1200

# Run 3
locust -f coldstart_locustfile.py \
  --host=$CLOUDRUN_HOST \
  --users=1 --spawn-rate=1 --run-time=3m --headless --csv=coldstart_run3

echo "Selesai. Kembalikan min-instances=1."