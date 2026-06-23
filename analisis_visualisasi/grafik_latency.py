"""
D.5 Script Grafik Perbandingan Latency (grafik_latency.py)
Generate 4 grafik: perbandingan P50/P95/P99, rasio, per-endpoint, dan tren.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
    'axes.linewidth': 0.8,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})

# Data median 3 run
cr_p50 = [140, 190, 220]
cr_p95 = [190, 300, 1300]
cr_p99 = [240, 420, 2200]
cr_avg = [127.0, 196.1, 317.7]

gke_p50 = [81, 1200, 7500]
gke_p95 = [220, 6100, 20000]
gke_p99 = [390, 6800, 20000]
gke_avg = [96.4, 1931, 9687]

# Per-endpoint Normal Load (median 3 run)
ep_names = ['GET /', 'GET /cart', 'POST /cart',
            'POST\n/cart/checkout', 'GET\n/product/{id}']
cr_ep = [150, 100, 140, 160, 73]
gke_ep = [100, 73, 92, 99, 43]

scenarios = ['Normal Load\n(100 users)', 'Peak Load\n(500 users)',
             'Spike Test\n(0→1000 users)']


# === Grafik 1: P50/P95/P99 per skenario ===
fig, axes = plt.subplots(1, 3, figsize=(14, 5))
metrics = [('P50 (Median Latency)', cr_p50, gke_p50),
           ('P95 (95th Percentile)', cr_p95, gke_p95),
           ('P99 (99th Percentile)', cr_p99, gke_p99)]
for idx, (title, cr_vals, gke_vals) in enumerate(metrics):
    ax = axes[idx]
    x = np.arange(len(scenarios))
    w = 0.35
    bars1 = ax.bar(x - w/2, cr_vals, w, label='Cloud Run',
                   color='white', edgecolor='black', linewidth=0.8, hatch='///')
    bars2 = ax.bar(x + w/2, gke_vals, w, label='GKE',
                   color='#999999', edgecolor='black', linewidth=0.8)
    ax.set_ylabel('Latency (ms)')
    ax.set_title(title, fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=9)
    ax.legend(fontsize=9)
    ax.set_yscale('log')
    ax.grid(axis='y', alpha=0.3)
    for bar in list(bars1) + list(bars2):
        h = bar.get_height()
        ax.annotate(f'{int(h):,}', xy=(bar.get_x() + bar.get_width()/2, h),
                   xytext=(0, 3), textcoords="offset points",
                   ha='center', fontsize=8)
fig.suptitle('Perbandingan latency Cloud Run vs GKE (median 3 run)',
             fontsize=13, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('grafik_latency_perbandingan.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✓ grafik_latency_perbandingan.png")


# === Grafik 2: Rasio latency ===
fig, ax = plt.subplots(figsize=(9, 5))
mult_p50 = [gke_p50[i]/cr_p50[i] for i in range(3)]
mult_p95 = [gke_p95[i]/cr_p95[i] for i in range(3)]
mult_p99 = [gke_p99[i]/cr_p99[i] for i in range(3)]
x = np.arange(len(scenarios))
w = 0.25
bars1 = ax.bar(x - w, mult_p50, w, label='P50',
               color='white', edgecolor='black', linewidth=0.8, hatch='///')
bars2 = ax.bar(x, mult_p95, w, label='P95',
               color='#bbbbbb', edgecolor='black', linewidth=0.8, hatch='...')
bars3 = ax.bar(x + w, mult_p99, w, label='P99',
               color='#666666', edgecolor='black', linewidth=0.8)
ax.set_ylabel('Rasio latency GKE/Cloud Run (x)')
ax.set_title('Rasio latency per skenario', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(scenarios)
ax.legend(fontsize=10)
ax.grid(axis='y', alpha=0.3)
ax.axhline(y=1, color='black', linestyle='--', linewidth=0.8, alpha=0.5)
ax.text(2.45, 1.3, '1x = setara', fontsize=9, style='italic', ha='right')
for bars in [bars1, bars2, bars3]:
    for bar in bars:
        h = bar.get_height()
        label = f'{h:.1f}x'
        if h < 1:
            label = f'{1/h:.1f}x\n(GKE lebih cepat)'
        ax.annotate(label, xy=(bar.get_x() + bar.get_width()/2, h),
                   xytext=(0, 3), textcoords="offset points",
                   ha='center', fontsize=8, fontweight='bold')
plt.tight_layout()
plt.savefig('grafik_latency_rasio.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✓ grafik_latency_rasio.png")


# === Grafik 3: Per-endpoint latency Normal Load ===
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(ep_names))
w = 0.35
bars1 = ax.bar(x - w/2, cr_ep, w, label='Cloud Run',
               color='white', edgecolor='black', linewidth=0.8, hatch='///')
bars2 = ax.bar(x + w/2, gke_ep, w, label='GKE',
               color='#999999', edgecolor='black', linewidth=0.8)
for i in range(len(ep_names)):
    diff = cr_ep[i] - gke_ep[i]
    pct = diff / gke_ep[i] * 100
    higher = max(cr_ep[i], gke_ep[i])
    ax.annotate(f'+{diff}ms\n(+{pct:.0f}%)', xy=(i, higher),
               xytext=(0, 8), textcoords="offset points",
               ha='center', fontsize=8, style='italic')
ax.set_ylabel('P50 Latency (ms)')
ax.set_title('Latency per endpoint — Normal Load (P50, median 3 run)\n'
             'Selisih = overhead TLS Cloud Run',
             fontsize=11, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(ep_names, fontsize=9)
ax.legend(fontsize=10)
ax.grid(axis='y', alpha=0.3)
for bar in list(bars1) + list(bars2):
    h = bar.get_height()
    ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h),
               xytext=(0, 2), textcoords="offset points",
               ha='center', fontsize=9)
plt.tight_layout()
plt.savefig('grafik_latency_per_endpoint.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✓ grafik_latency_per_endpoint.png")


# === Grafik 4: Tren avg latency ===
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(len(scenarios))
ax.plot(x, cr_avg, marker='o', markersize=8, color='black',
        linewidth=1.5, linestyle='-', label='Cloud Run (avg latency)')
ax.plot(x, gke_avg, marker='s', markersize=8, color='black',
        linewidth=1.5, linestyle='--', label='GKE (avg latency)')
for i in range(len(scenarios)):
    ax.annotate(f'{int(cr_avg[i]):,}ms', xy=(i, cr_avg[i]),
               xytext=(-40, 10), textcoords="offset points", fontsize=9)
    ax.annotate(f'{int(gke_avg[i]):,}ms', xy=(i, gke_avg[i]),
               xytext=(10, -15), textcoords="offset points", fontsize=9)
ax.fill_between(x, cr_avg, gke_avg, alpha=0.15, color='gray')
ax.annotate('Gap semakin\nmembesar →', xy=(1.5, 2000),
            fontsize=9, style='italic', ha='center')
ax.set_ylabel('Average latency (ms)')
ax.set_title('Tren rata-rata latency seiring peningkatan beban',
             fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(scenarios)
ax.legend(fontsize=10)
ax.set_yscale('log')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('grafik_latency_trend.png', dpi=300, bbox_inches='tight')
plt.close()
print("  ✓ grafik_latency_trend.png")

print("\nSelesai: 4 grafik latency")