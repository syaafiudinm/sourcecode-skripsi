"""
D.3 Script Grafik Monitoring GKE (grafik_monitoring_gke.py)
Generate grafik: Memory Usage, Container Restarts, Logs by Severity.
Input: Memory_Request___Used__Top_5_Clusters_.csv,
       Container_Restarts_Min___Top_5_Clusters_.csv,
       GKE_Logs_by_Severity.csv
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
    'axes.linewidth': 0.8,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})


def parse_ts(s):
    return datetime.strptime(s.split(' GMT')[0], "%a %b %d %Y %H:%M:%S")


# ===== Memory =====
with open('Memory_Request___Used__Top_5_Clusters_.csv') as f:
    lines = f.readlines()
mem_ts, mem_vals = [], []
for line in lines[3:]:
    parts = line.strip().split(',')
    if len(parts) >= 2 and parts[1] != 'undefined':
        try:
            mem_ts.append(parse_ts(parts[0]))
            mem_vals.append(float(parts[1]))
        except:
            pass

# ===== Container Restarts =====
with open('Container_Restarts_Min___Top_5_Clusters_.csv') as f:
    lines = f.readlines()
restart_ts, restart_vals = [], []
for line in lines[3:]:
    parts = line.strip().split(',')
    if len(parts) >= 2 and parts[1] != 'undefined':
        try:
            restart_ts.append(parse_ts(parts[0]))
            restart_vals.append(float(parts[1]))
        except:
            pass

# ===== GKE Logs =====
with open('GKE_Logs_by_Severity.csv') as f:
    lines = f.readlines()
log_ts, log_info, log_debug, log_error = [], [], [], []
for line in lines[3:]:
    parts = line.strip().split(',')
    if len(parts) >= 5:
        try:
            log_ts.append(parse_ts(parts[0]))
            log_debug.append(float(parts[1]) if parts[1] != 'undefined' else 0)
            log_error.append(float(parts[3]) if parts[3] != 'undefined' else 0)
            log_info.append(float(parts[4]) if parts[4] != 'undefined' else 0)
        except:
            pass

# ===== Plot 3 Panel =====
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10))

# Panel 1: Memory
ax1.plot(mem_ts, mem_vals, marker='o', markersize=3, color='black', linewidth=0.8)
ax1.set_ylabel('Memory Used (%)')
ax1.set_title('Memory Usage GKE Cluster (April 2026)', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3, linewidth=0.5)
ax1.set_ylim(0, 100)
avg_mem = np.mean(mem_vals)
ax1.axhline(y=avg_mem, color='black', linestyle=':', linewidth=1, alpha=0.7)
ax1.text(mem_ts[-1], avg_mem + 2, f'Rata-rata: {avg_mem:.1f}%',
         ha='right', fontsize=9, style='italic')
ax1.text(0.02, 0.95, f'Kapasitas total: 48 GB (3 nodes x 16 GB)\n'
         f'Rata-rata penggunaan: {avg_mem:.1f}%',
         transform=ax1.transAxes, fontsize=9, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.8))

# Panel 2: Container Restarts
ax2.bar(restart_ts, restart_vals, width=0.08, color='#666666',
        edgecolor='black', linewidth=0.3)
ax2.set_ylabel('Restarts/min')
ax2.set_title('Container Restarts GKE Cluster (April 2026)', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.3, linewidth=0.5)
ax2.set_ylim(0, max(restart_vals) * 1.3 if max(restart_vals) > 0 else 1)
nonzero = sum(1 for v in restart_vals if v > 0)
ax2.text(0.02, 0.95, f'Data points dengan restart: {nonzero}/{len(restart_vals)}\n'
         f'Mayoritas waktu: 0 restarts (stabil)',
         transform=ax2.transAxes, fontsize=9, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.8))

# Panel 3: Logs by Severity
ax3.bar(log_ts, log_info, width=0.6, label='INFO',
        color='#cccccc', edgecolor='black', linewidth=0.3)
ax3.bar(log_ts, log_debug, width=0.6, bottom=log_info, label='DEBUG',
        color='#999999', edgecolor='black', linewidth=0.3)
ax3.bar(log_ts, log_error, width=0.6,
        bottom=[i + d for i, d in zip(log_info, log_debug)],
        label='ERROR', color='#444444', edgecolor='black', linewidth=0.3)
ax3.set_ylabel('Log entries/sec')
ax3.set_xlabel('Waktu')
ax3.set_title('GKE Logs by Severity (April 2026)', fontsize=12, fontweight='bold')
ax3.legend(fontsize=9, loc='upper right')
ax3.grid(True, alpha=0.3, linewidth=0.5)
avg_error = np.mean(log_error)
ax3.text(0.02, 0.95, f'Error rate rata-rata: {avg_error:.3f} entries/sec\n'
         f'Mayoritas log: INFO dan DEBUG',
         transform=ax3.transAxes, fontsize=9, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.8))

for ax in [ax1, ax2, ax3]:
    ax.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('grafik_monitoring_gke.png', dpi=300, bbox_inches='tight')
plt.close()
print("Selesai: grafik_monitoring_gke.png")