"""
Script untuk generate grafik perbandingan skripsi
Analisis Komparasi Deployment Serverless vs Container-Based

Cara pakai:
1. pip install matplotlib numpy
2. python generate_charts.py
3. Grafik tersimpan di folder 'grafik/'

Semua data diambil dari file Excel hasil Locust load testing.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os

# Buat folder output
out = "grafik"
os.makedirs(out, exist_ok=True)

# Style setting - Times New Roman, hitam putih, 300 DPI
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 11,
    'axes.linewidth': 0.8,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})


# ===================================================================
# DATA AKTUAL DARI EXCEL (18 file load testing)
# ===================================================================

# Normal Load Aggregated (3 runs masing-masing)
cr_normal = {
    'p50': [140, 140, 130], 'p95': [190, 200, 180], 'p99': [240, 240, 230],
    'rps': [48.40, 48.03, 48.72], 'avg': [129.1, 130.8, 121.0],
    'req': [14507, 14354, 14557], 'fail': [0, 0, 0]
}
gke_normal = {
    'p50': [82, 77, 81], 'p95': [220, 220, 230], 'p99': [390, 410, 390],
    'rps': [48.91, 48.90, 49.30], 'avg': [96.4, 93.5, 98.3],
    'req': [14646, 14642, 14753], 'fail': [0, 0, 0]
}

# Peak Load Aggregated
cr_peak = {
    'p50': [220, 190, 190], 'p95': [550, 290, 300], 'p99': [780, 390, 420],
    'rps': [225.91, 232.06, 232.23], 'avg': [258.9, 196.1, 196.5],
    'req': [40544, 41661, 41720], 'fail': [0, 0, 0]
}
gke_peak = {
    'p50': [3500, 1200, 760], 'p95': [6100, 6400, 2500], 'p99': [6800, 7900, 2900],
    'rps': [87.19, 126.16, 164.98], 'avg': [3626.1, 1930.8, 1040.1],
    'req': [15673, 22578, 29539], 'fail': [0, 390, 0]
}

# Spike Test Aggregated
cr_spike = {
    'p50': [210, 220, 220], 'p95': [1300, 1300, 1300], 'p99': [2200, 2100, 2300],
    'rps': [464.08, 461.66, 455.17], 'avg': [312.8, 317.7, 348.9],
    'req': [13503, 13432, 13259], 'fail': [0, 0, 0]
}
gke_spike = {
    'p50': [9100, 7500, 4000], 'p95': [18000, 20000, 14000], 'p99': [20000, 20000, 15000],
    'rps': [69.58, 70.57, 153.42], 'avg': [10002.6, 9686.9, 4182.5],
    'req': [2074, 2099, 4464], 'fail': [0, 0, 0]
}

# Per-endpoint Normal Load (median dari 3 run)
ep_names = ['GET /', 'GET /cart', 'POST /cart', 'POST\n/cart/checkout', 'GET\n/product/{id}']
cr_ep_p50 = [150, 100, 140, 160, 73]
cr_ep_p95 = [170, 190, 230, 240, 87]
cr_ep_p99 = [210, 230, 260, 280, 120]
gke_ep_p50 = [100, 73, 92, 99, 43]
gke_ep_p95 = [260, 190, 210, 220, 110]
gke_ep_p99 = [490, 330, 350, 360, 230]


def median(lst):
    s = sorted(lst)
    return s[len(s) // 2]


# ===================================================================
# GRAFIK 3.1 / 3.2 / 3.3: Response time per skenario (P50/P95/P99)
# ===================================================================
def plot_scenario_runs(cr_data, gke_data, scenario_name, filename):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    metrics = ['p50', 'p95', 'p99']
    titles = ['P50 (Median)', 'P95 (Persentil ke-95)', 'P99 (Persentil ke-99)']

    for idx, (metric, title) in enumerate(zip(metrics, titles)):
        ax = axes[idx]
        runs = ['Run 1', 'Run 2', 'Run 3']
        x = np.arange(len(runs))
        w = 0.35

        cr_vals = cr_data[metric]
        gke_vals = gke_data[metric]

        bars1 = ax.bar(x - w/2, cr_vals, w, label='Cloud Run',
                       color='white', edgecolor='black', linewidth=0.8, hatch='///')
        bars2 = ax.bar(x + w/2, gke_vals, w, label='GKE',
                       color='#999999', edgecolor='black', linewidth=0.8)

        ax.set_xlabel('Repetisi')
        ax.set_ylabel('Response time (ms)')
        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(runs)
        ax.legend(fontsize=9)

        for bar in bars1:
            h = bar.get_height()
            ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h),
                       xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)
        for bar in bars2:
            h = bar.get_height()
            ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h),
                       xytext=(0, 3), textcoords="offset points", ha='center', fontsize=8)

    fig.suptitle(f'Perbandingan response time — {scenario_name}',
                 fontsize=13, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{out}/{filename}', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ {filename}")


# ===================================================================
# GRAFIK 3.4: Ringkasan median semua skenario (skala log)
# ===================================================================
def plot_summary_percentiles():
    fig, ax = plt.subplots(figsize=(10, 5))

    scenarios = ['Normal\nP50', 'Normal\nP95', 'Normal\nP99',
                 'Peak\nP50', 'Peak\nP95', 'Peak\nP99',
                 'Spike\nP50', 'Spike\nP95', 'Spike\nP99']

    cr_vals = [
        median(cr_normal['p50']), median(cr_normal['p95']), median(cr_normal['p99']),
        median(cr_peak['p50']), median(cr_peak['p95']), median(cr_peak['p99']),
        median(cr_spike['p50']), median(cr_spike['p95']), median(cr_spike['p99']),
    ]
    gke_vals = [
        median(gke_normal['p50']), median(gke_normal['p95']), median(gke_normal['p99']),
        median(gke_peak['p50']), median(gke_peak['p95']), median(gke_peak['p99']),
        median(gke_spike['p50']), median(gke_spike['p95']), median(gke_spike['p99']),
    ]

    x = np.arange(len(scenarios))
    w = 0.35

    ax.bar(x - w/2, cr_vals, w, label='Cloud Run',
           color='white', edgecolor='black', linewidth=0.8, hatch='///')
    ax.bar(x + w/2, gke_vals, w, label='GKE',
           color='#999999', edgecolor='black', linewidth=0.8)

    ax.set_ylabel('Response time (ms)')
    ax.set_title('Ringkasan perbandingan response time — median 3 run',
                 fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, fontsize=9)
    ax.legend()
    ax.set_yscale('log')
    ax.set_ylim(50, 30000)
    ax.grid(axis='y', alpha=0.3, linewidth=0.5)

    # Label nilai di atas bar
    for i, (cv, gv) in enumerate(zip(cr_vals, gke_vals)):
        ax.annotate(f'{int(cv)}', xy=(i - w/2, cv),
                   xytext=(0, 3), textcoords="offset points", ha='center', fontsize=7)
        ax.annotate(f'{int(gv)}', xy=(i + w/2, gv),
                   xytext=(0, 3), textcoords="offset points", ha='center', fontsize=7)

    # Garis pemisah antar skenario
    for sep in [2.5, 5.5]:
        ax.axvline(x=sep, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_4_ringkasan_median.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_4_ringkasan_median.png")


# ===================================================================
# GRAFIK 3.5: Throughput (RPS)
# ===================================================================
def plot_throughput():
    fig, ax = plt.subplots(figsize=(8, 4.5))

    scenarios = ['Normal Load\n(100 users)', 'Peak Load\n(500 users)',
                 'Spike Test\n(0→1000 users)']
    cr_rps = [median(cr_normal['rps']), median(cr_peak['rps']), median(cr_spike['rps'])]
    gke_rps = [median(gke_normal['rps']), median(gke_peak['rps']), median(gke_spike['rps'])]

    x = np.arange(len(scenarios))
    w = 0.35

    bars1 = ax.bar(x - w/2, cr_rps, w, label='Cloud Run',
                   color='white', edgecolor='black', linewidth=0.8, hatch='///')
    bars2 = ax.bar(x + w/2, gke_rps, w, label='GKE',
                   color='#999999', edgecolor='black', linewidth=0.8)

    ax.set_ylabel('Throughput (requests per second)')
    ax.set_title('Perbandingan throughput — median 3 run',
                 fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3, linewidth=0.5)

    for bar in bars1 + bars2:
        h = bar.get_height()
        ax.annotate(f'{h:.1f}', xy=(bar.get_x() + bar.get_width()/2, h),
                   xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)

    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_5_throughput.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_5_throughput.png")


# ===================================================================
# GRAFIK 3.6: Total Requests
# ===================================================================
def plot_total_requests():
    fig, ax = plt.subplots(figsize=(8, 4.5))

    scenarios = ['Normal Load\n(100 users)', 'Peak Load\n(500 users)',
                 'Spike Test\n(0→1000 users)']
    cr_req = [median(cr_normal['req']), median(cr_peak['req']), median(cr_spike['req'])]
    gke_req = [median(gke_normal['req']), median(gke_peak['req']), median(gke_spike['req'])]

    x = np.arange(len(scenarios))
    w = 0.35

    bars1 = ax.bar(x - w/2, cr_req, w, label='Cloud Run',
                   color='white', edgecolor='black', linewidth=0.8, hatch='///')
    bars2 = ax.bar(x + w/2, gke_req, w, label='GKE',
                   color='#999999', edgecolor='black', linewidth=0.8)

    ax.set_ylabel('Total requests')
    ax.set_title('Perbandingan total requests yang diproses — median 3 run',
                 fontsize=11, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3, linewidth=0.5)

    for bar in bars1 + bars2:
        h = bar.get_height()
        ax.annotate(f'{int(h):,}', xy=(bar.get_x() + bar.get_width()/2, h),
                   xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)

    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_6_total_requests.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_6_total_requests.png")


# ===================================================================
# GRAFIK 3.7: Per-endpoint Normal Load
# ===================================================================
def plot_per_endpoint():
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    metrics = [('P50', cr_ep_p50, gke_ep_p50),
               ('P95', cr_ep_p95, gke_ep_p95),
               ('P99', cr_ep_p99, gke_ep_p99)]

    for idx, (title, cr_vals, gke_vals) in enumerate(metrics):
        ax = axes[idx]
        x = np.arange(len(ep_names))
        w = 0.35

        bars1 = ax.bar(x - w/2, cr_vals, w, label='Cloud Run',
                       color='white', edgecolor='black', linewidth=0.8, hatch='///')
        bars2 = ax.bar(x + w/2, gke_vals, w, label='GKE',
                       color='#999999', edgecolor='black', linewidth=0.8)

        ax.set_ylabel('Response time (ms)')
        ax.set_title(f'{title} per endpoint', fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(ep_names, fontsize=8)
        ax.legend(fontsize=8)

        for bar in bars1 + bars2:
            h = bar.get_height()
            ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width()/2, h),
                       xytext=(0, 2), textcoords="offset points", ha='center', fontsize=7)

    fig.suptitle('Perbandingan per-endpoint — Normal Load (median 3 run)',
                 fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_7_per_endpoint.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_7_per_endpoint.png")


# ===================================================================
# GRAFIK 3.8: Progressive Warming GKE
# ===================================================================
def plot_progressive_warming():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

    runs = ['Run 1', 'Run 2', 'Run 3']
    x = np.arange(len(runs))

    # Kiri: P50
    p50 = gke_peak['p50']
    bars = ax1.bar(x, p50, 0.5, color=['#cccccc', '#999999', '#555555'],
                   edgecolor='black', linewidth=0.8)
    ax1.set_ylabel('P50 response time (ms)')
    ax1.set_title('P50 GKE — Peak Load', fontsize=11, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(runs)
    for bar in bars:
        h = bar.get_height()
        ax1.annotate(f'{int(h):,}ms', xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 4), textcoords="offset points", ha='center',
                    fontsize=10, fontweight='bold')

    ax1.annotate('', xy=(2, 900), xytext=(0, 3300),
                arrowprops=dict(arrowstyle='->', color='black', lw=1.5))
    ax1.text(1, 2400, '↓ 78% improvement', ha='center', fontsize=9, style='italic')

    # Kanan: RPS + Total Requests
    rps = gke_peak['rps']
    req = gke_peak['req']

    ax2.bar(x - 0.2, rps, 0.35, label='RPS',
            color='#999999', edgecolor='black', linewidth=0.8)
    ax2b = ax2.twinx()
    ax2b.bar(x + 0.2, req, 0.35, label='Total requests',
             color='white', edgecolor='black', linewidth=0.8, hatch='...')

    ax2.set_ylabel('RPS (requests/second)')
    ax2b.set_ylabel('Total requests')
    ax2.set_title('Throughput GKE — Peak Load', fontsize=11, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(runs)

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2b.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, fontsize=9)

    fig.suptitle('Pola progressive warming pada GKE — Peak Load',
                 fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_8_progressive_warming.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_8_progressive_warming.png")


# ===================================================================
# GRAFIK 3.9: Cost Comparison
# ===================================================================
def plot_cost():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    # Kiri: Biaya aktual dari GCP Billing
    services = ['Compute Engine\n(GKE nodes)', 'Kubernetes Engine\n(mgmt fee)',
                'Networking', 'Cloud Run']
    costs = [901699, 269385, 123802, 34380]

    bars = ax1.barh(services, costs,
                    color=['#999999', '#999999', '#bbbbbb', 'white'],
                    edgecolor='black', linewidth=0.8,
                    hatch=[None, None, None, '///'])
    ax1.set_xlabel('Biaya (Rp)')
    ax1.set_title('Biaya aktual — April 2026', fontsize=11, fontweight='bold')
    for bar, cost in zip(bars, costs):
        ax1.text(bar.get_width() + 15000, bar.get_y() + bar.get_height()/2,
                f'Rp{cost:,.0f}', va='center', fontsize=9)

    # Kanan: Proyeksi bulanan
    scenarios = ['Idle\n(0 traffic)', 'Low\n(~1M req)', 'Medium\n(~10M req)',
                 'High\n(~100M req)']
    gke_cost = [398, 398, 398, 398]
    cr_cost = [0, 7.5, 65, 650]

    x = np.arange(len(scenarios))
    w = 0.35
    ax2.bar(x - w/2, gke_cost, w, label='GKE',
            color='#999999', edgecolor='black', linewidth=0.8)
    ax2.bar(x + w/2, cr_cost, w, label='Cloud Run',
            color='white', edgecolor='black', linewidth=0.8, hatch='///')
    ax2.set_ylabel('Biaya per bulan (USD)')
    ax2.set_title('Proyeksi biaya bulanan', fontsize=11, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios, fontsize=9)
    ax2.legend()

    ax2.annotate('Break-even\n~50-80M req/bln', xy=(2.5, 400), fontsize=9,
                ha='center', style='italic',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray'))

    fig.suptitle('Analisis cost efficiency', fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_9_cost.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_9_cost.png")


# ===================================================================
# GRAFIK 3.10: Spike Test Consistency
# ===================================================================
def plot_spike_consistency():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

    runs = ['Run 1', 'Run 2', 'Run 3']
    x = np.arange(len(runs))

    # Cloud Run P95
    cr_p95 = cr_spike['p95']
    ax1.bar(x, cr_p95, 0.5, color='white', edgecolor='black', linewidth=0.8, hatch='///')
    ax1.set_ylabel('P95 response time (ms)')
    ax1.set_title('Cloud Run — Spike Test P95', fontsize=11, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(runs)
    ax1.set_ylim(0, 22000)
    for i, v in enumerate(cr_p95):
        ax1.text(i, v + 200, f'{v:,}ms', ha='center', fontsize=10, fontweight='bold')
    ax1.text(1, 3000, 'Identik di seluruh run\n→ scaling stateless', ha='center',
            fontsize=9, style='italic',
            bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray'))

    # GKE P95
    gke_p95 = gke_spike['p95']
    ax2.bar(x, gke_p95, 0.5, color='#999999', edgecolor='black', linewidth=0.8)
    ax2.set_ylabel('P95 response time (ms)')
    ax2.set_title('GKE — Spike Test P95', fontsize=11, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(runs)
    ax2.set_ylim(0, 22000)
    for i, v in enumerate(gke_p95):
        ax2.text(i, v + 200, f'{v:,}ms', ha='center', fontsize=10, fontweight='bold')
    ax2.text(1, 3000, 'Varians tinggi\n→ HPA lag', ha='center',
            fontsize=9, style='italic',
            bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray'))

    fig.suptitle('Konsistensi Spike Test — Cloud Run vs GKE',
                 fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{out}/grafik_3_10_spike_consistency.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ grafik_3_10_spike_consistency.png")


# ===================================================================
# JALANKAN SEMUA
# ===================================================================
if __name__ == '__main__':
    print("=== Generating charts ===\n")

    print("Skenario per-run:")
    plot_scenario_runs(cr_normal, gke_normal,
                       'Normal Load (100 users, 5 menit)',
                       'grafik_3_1_normal_load_runs.png')
    plot_scenario_runs(cr_peak, gke_peak,
                       'Peak Load (500 users, 3 menit)',
                       'grafik_3_2_peak_load_runs.png')
    plot_scenario_runs(cr_spike, gke_spike,
                       'Spike Test (0→1000 users, 30 detik)',
                       'grafik_3_3_spike_test_runs.png')

    print("\nRingkasan:")
    plot_summary_percentiles()
    plot_throughput()
    plot_total_requests()

    print("\nPer-endpoint:")
    plot_per_endpoint()

    print("\nAnalisis lanjutan:")
    plot_progressive_warming()
    plot_cost()
    plot_spike_consistency()

    print(f"\n=== Selesai! 10 grafik tersimpan di folder '{out}/' ===")