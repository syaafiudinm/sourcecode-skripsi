"""
D.4 Script Grafik Load Balancer Backend Latency (grafik_lb_latency.py)
Input: Load_Balancer_Backend_Latency_1.csv (P50),
       Load_Balancer_Backend_Latency_2.csv (P95),
       Load_Balancer_Backend_Latency_3.csv (P99)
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


def parse_csv(path):
    with open(path) as f:
        lines = f.readlines()
    ts, vals = [], []
    for line in lines[2:]:
        parts = line.strip().split(',')
        if len(parts) >= 2 and parts[1] not in ('undefined', '[object Object]', ''):
            try:
                t = datetime.strptime(parts[0].split(' GMT')[0], "%a %b %d %Y %H:%M:%S")
                ts.append(t)
                vals.append(float(parts[1]))
            except:
                pass
    return ts, vals


ts_p50, vals_p50 = parse_csv('Load_Balancer_Backend_Latency_1.csv')
ts_p95, vals_p95 = parse_csv('Load_Balancer_Backend_Latency_2.csv')
ts_p99, vals_p99 = parse_csv('Load_Balancer_Backend_Latency_3.csv')

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7),
                                gridspec_kw={'height_ratios': [2, 1]})

# Panel atas: P50, P95, P99 (skala log)
ax1.plot(ts_p50, vals_p50, marker='o', markersize=5, color='black',
         linewidth=1, linestyle='-', label='P50')
ax1.plot(ts_p95, vals_p95, marker='s', markersize=5, color='black',
         linewidth=1, linestyle='--', label='P95')
ax1.plot(ts_p99, vals_p99, marker='D', markersize=5, color='black',
         linewidth=1, linestyle='-.', label='P99')
ax1.set_ylabel('Backend latency (ms)')
ax1.set_title('Load Balancer Backend Latency (April 2026)',
              fontsize=12, fontweight='bold')
ax1.set_yscale('log')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3, linewidth=0.5)

max_p99_idx = np.argmax(vals_p99)
ax1.annotate(f'P99 spike: {vals_p99[max_p99_idx]:,.0f}ms',
             xy=(ts_p99[max_p99_idx], vals_p99[max_p99_idx]),
             xytext=(30, -20), textcoords='offset points',
             fontsize=9, style='italic',
             arrowprops=dict(arrowstyle='->', color='black', lw=0.8),
             bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray'))

avg_p50 = np.mean(vals_p50)
ax1.text(0.02, 0.05,
         f'P50 rata-rata: {avg_p50:.1f}ms | '
         f'P95 rata-rata: {np.mean(vals_p95):,.0f}ms | '
         f'P99 rata-rata: {np.mean(vals_p99):,.0f}ms',
         transform=ax1.transAxes, fontsize=9,
         bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.8))

# Panel bawah: P50 saja (skala linear)
ax2.plot(ts_p50, vals_p50, marker='o', markersize=5, color='black',
         linewidth=1, linestyle='-', label='P50 (median)')
ax2.set_ylabel('P50 latency (ms)')
ax2.set_xlabel('Waktu')
ax2.set_title('P50 Backend Latency (skala linear)', fontsize=11, fontweight='bold')
ax2.grid(True, alpha=0.3, linewidth=0.5)
ax2.legend(fontsize=9)
ax2.axhline(y=avg_p50, color='black', linestyle=':', linewidth=1, alpha=0.7)
ax2.text(ts_p50[-1], avg_p50 + 0.5, f'Rata-rata: {avg_p50:.1f}ms',
         ha='right', fontsize=9, style='italic')

for ax in [ax1, ax2]:
    ax.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('grafik_lb_latency.png', dpi=300, bbox_inches='tight')
plt.close()
print("Selesai: grafik_lb_latency.png")