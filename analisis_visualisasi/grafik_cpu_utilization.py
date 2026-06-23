"""
Script untuk generate grafik CPU Utilization dari data GCP Monitoring
File input: CPU_Utilization__Top_5_VMs_.csv (export dari Google Cloud Monitoring)

Cara pakai:
1. pip install matplotlib numpy pandas
2. Taruh file CSV di folder yang sama
3. python grafik_cpu_utilization.py
4. Output: grafik_cpu_utilization.png
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime

# ===== BACA CSV =====
csv_path = "CPU_Utilization__Top_5_VMs_.csv"

# Baca header untuk ambil nama VM
with open(csv_path, 'r') as f:
    lines = f.readlines()

# Baris ke-5 (index 4) berisi nama VM
names_line = lines[4].strip().split(',')
vm_names_raw = names_line[1:]  # skip kolom pertama

# Simplifikasi nama VM
vm_labels = []
for name in vm_names_raw:
    if 'locust' in name:
        vm_labels.append('locust-runner')
    elif 'default-pool' in name:
        # Ambil 4 karakter terakhir dari nama node
        short = name.split('-')[-1] if name else name
        vm_labels.append(f'GKE node ({short})')
    else:
        vm_labels.append(name[:20])

# Baca data mulai baris ke-6 (index 5)
timestamps = []
data_cols = {i: [] for i in range(len(vm_labels))}

for line in lines[5:]:
    parts = line.strip().split(',')
    if len(parts) < 2:
        continue

    # Parse timestamp
    ts_str = parts[0]
    try:
        # Format: "Fri Apr 03 2026 15:00:00 GMT+0800 (...)"
        ts_clean = ts_str.split(' GMT')[0]
        ts = datetime.strptime(ts_clean, "%a %b %d %Y %H:%M:%S")
        timestamps.append(ts)

        # Parse values
        for i in range(len(vm_labels)):
            val = parts[i + 1] if i + 1 < len(parts) else 'undefined'
            if val == 'undefined' or val == '':
                data_cols[i].append(np.nan)
            else:
                data_cols[i].append(float(val) * 100)  # konversi ke persen
    except (ValueError, IndexError):
        continue

# ===== PISAHKAN GKE NODES vs LOCUST =====
gke_indices = [i for i, label in enumerate(vm_labels) if 'GKE' in label]
locust_indices = [i for i, label in enumerate(vm_labels) if 'locust' in label]

# ===== GRAFIK =====
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), gridspec_kw={'height_ratios': [3, 1]})

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
})

# --- Panel Atas: GKE Nodes ---
markers = ['o', 's', 'D', '^', 'v']
linestyles = ['-', '--', '-.', ':']

for idx, i in enumerate(gke_indices):
    vals = data_cols[i]
    # Filter NaN untuk plot
    valid = [(t, v) for t, v in zip(timestamps, vals) if not np.isnan(v)]
    if valid:
        ts_valid, vals_valid = zip(*valid)
        ax1.plot(ts_valid, vals_valid,
                marker=markers[idx % len(markers)], markersize=4,
                linestyle=linestyles[idx % len(linestyles)],
                color='black', linewidth=0.8,
                label=vm_labels[i])

ax1.set_ylabel('CPU Utilization (%)')
ax1.set_title('CPU Utilization GKE Nodes — Google Cloud Monitoring (April 2026)',
              fontsize=12, fontweight='bold')
ax1.legend(fontsize=9, loc='upper right')
ax1.grid(True, alpha=0.3, linewidth=0.5)
ax1.set_ylim(0, 20)

# Tambah garis rata-rata
all_gke_vals = []
for i in gke_indices:
    all_gke_vals.extend([v for v in data_cols[i] if not np.isnan(v)])
if all_gke_vals:
    avg_cpu = np.mean(all_gke_vals)
    ax1.axhline(y=avg_cpu, color='black', linestyle=':', linewidth=1, alpha=0.7)
    ax1.text(timestamps[-1], avg_cpu + 0.5, f'Rata-rata: {avg_cpu:.2f}%',
            ha='right', fontsize=9, style='italic')

# Anotasi
ax1.text(0.02, 0.95, f'Kapasitas total: 12 vCPU (3 nodes × 4 vCPU)\n'
         f'Utilisasi rata-rata: {avg_cpu:.2f}% — bukti over-provisioning',
         transform=ax1.transAxes, fontsize=9, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.8))

# --- Panel Bawah: Locust Runner ---
for idx, i in enumerate(locust_indices):
    vals = data_cols[i]
    valid = [(t, v) for t, v in zip(timestamps, vals) if not np.isnan(v)]
    if valid:
        ts_valid, vals_valid = zip(*valid)
        ax2.plot(ts_valid, vals_valid,
                marker='o', markersize=4,
                linestyle='-', color='black', linewidth=0.8,
                label=vm_labels[i])

ax2.set_ylabel('CPU Utilization (%)')
ax2.set_xlabel('Waktu')
ax2.set_title('CPU Utilization Locust Runner (e2-medium)', fontsize=11, fontweight='bold')
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3, linewidth=0.5)
ax2.set_ylim(0, 20)

# Rotate x labels
for ax in [ax1, ax2]:
    ax.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('grafik_cpu_utilization.png', dpi=300, bbox_inches='tight')
plt.close()

print("✓ grafik_cpu_utilization.png")
print(f"  GKE nodes rata-rata CPU: {avg_cpu:.3f}%")
print(f"  Data points: {len(timestamps)} timestamps, {len(gke_indices)} GKE nodes, {len(locust_indices)} locust runner")