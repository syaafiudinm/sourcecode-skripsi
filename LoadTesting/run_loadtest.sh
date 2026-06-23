#!/bin/bash
# ============================================================
# C.2 Perintah Eksekusi Load Testing
# ============================================================
#
# Dijalankan dari VM e2-medium di region asia-southeast2
# Setiap skenario diulang 3 kali dengan jeda 90 detik

CLOUDRUN_HOST="https://frontend-282454297405.asia-southeast2.run.app"
# GKE_HOST="http://<GKE_EXTERNAL_IP>"

# === CLOUD RUN ===

# Normal Load (100 users, 5 menit)
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=100 --spawn-rate=10 --run-time=5m --headless --csv=cloudrun_normal_run1
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=100 --spawn-rate=10 --run-time=5m --headless --csv=cloudrun_normal_run2
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=100 --spawn-rate=10 --run-time=5m --headless --csv=cloudrun_normal_run3

# Peak Load (500 users, 3 menit)
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=500 --spawn-rate=8 --run-time=3m --headless --csv=cloudrun_peak_run1
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=500 --spawn-rate=8 --run-time=3m --headless --csv=cloudrun_peak_run2
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=500 --spawn-rate=8 --run-time=3m --headless --csv=cloudrun_peak_run3

# Spike Test (0→1000 users, 30 detik)
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=1000 --spawn-rate=1000 --run-time=30s --headless --csv=cloudrun_spike_run1
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=1000 --spawn-rate=1000 --run-time=30s --headless --csv=cloudrun_spike_run2
sleep 90
locust -f locustfile.py --host=$CLOUDRUN_HOST \
  --users=1000 --spawn-rate=1000 --run-time=30s --headless --csv=cloudrun_spike_run3

# === GKE ===
# Perintah yang sama dengan mengganti --host ke GKE_HOST