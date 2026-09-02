import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from scipy.stats import f_oneway, ttest_rel

# Part 1: RTT data from directed pairs, grouped by route
pairs = [
    'Virginia -> Singapore',
    'Singapore -> Virginia',
    'California -> Singapore',
    'Singapore -> California',
    'Virginia -> California',
    'California -> Virginia',
]

# Part 1 data
avg_rtt = [218.650, 218.864, 175.752, 175.722, 74.880, 74.871]
std_dev = [0.042, 0.786, 0.012, 0.018, 0.017, 0.049]

# Part 2 data
avg_rtt_iperf = [221.530, 221.576, 181.705, 181.588, 74.963, 74.817]
std_dev_iperf = [0.077, 0.095, 0.126, 0.024, 0.168, 0.043]

# Part 3 data - Virginia -> Singapore iperf with different buffer sizes
# Receiver bitrate (Mbps) for each buffer size
# (baseline found from tcp_rmem since iperf uses TCP)
buffer_sizes = ['4K', '16K', '64K', 'Baseline (128K)', '256K']
throughput_receiver = [26.9, 86.0, 97.1, 96.4, 103.0]

col1 = '#3b82f6'
col2 = '#10b981'
colors = [col1, col2, col1, col2, col1, col2]


def print_rtt(rtt, std, iperf):
    # Space out different directed pairs
    within_group_spacing = 0.8
    between_group_spacing = 1.6

    # Calculate x positions for 3 groups of 2 items each
    x_pos = []
    for group in range(3):
        group_start = group * (2 * within_group_spacing + between_group_spacing)
        x_pos.append(group_start)
        x_pos.append(group_start + within_group_spacing)

    # Directional differences: forward - reverse
    diff_names = ['Virginia <-> Singapore', 'California <-> Singapore', 'Virginia <-> California']
    diffs = [rtt[0] - rtt[1], rtt[2] - rtt[3], rtt[4] - rtt[5]]
    print("Directional differences (forward - reverse):")
    for name, diff in zip(diff_names, diffs):
        print(f"  {name}: {diff:.4f} ms")

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(x_pos, rtt, yerr=std, capsize=5, color=colors, alpha=0.8, error_kw={'elinewidth': 2}, width=0.7)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(pairs, rotation=45, ha='right')
    ax.set_ylabel('Average RTT (ms)', fontsize=12, fontweight='bold')
    ax.set_title(f'Average RTT Between EC2 Instances{" (with Reverse Traffic)" if iperf else ""}', fontsize=14, fontweight='bold', pad=16)

    # Add thick separator caps between groups
    for group in range(1, 3):  # 3 groups, so 2 separators
        sep_pos = (group - 0.5) * (2 * within_group_spacing + between_group_spacing) + within_group_spacing - 0.35
        ax.plot([sep_pos, sep_pos], [0, 220], color='gray', linewidth=0.5, alpha=0.5, solid_capstyle='butt')

    ax.set_xlim(-0.5, max(x_pos) + 0.5)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(f"avg_rtt{"_perf" if iperf else ""}.png")
    plt.show()


def print_pair_rtt(rtt, std):
    # Each pair has [baseline_rtt, iperf_rtt] with corresponding std values
    # Flatten into separate arrays for plotting
    rtt_flat = []
    std_flat = []
    bar_colors = []

    for i, pair in enumerate(pairs):
        # Baseline RTT
        rtt_flat.append(rtt[i][0])
        std_flat.append(std[i][0])
        bar_colors.append(col1)

        # RTT with traffic
        rtt_flat.append(rtt[i][1])
        std_flat.append(std[i][1])
        bar_colors.append(col2)

    # Perform paired t-test: baseline vs with-traffic for each location
    baseline_vals = [rtt[i][0] for i in range(6)]
    traffic_vals = [rtt[i][1] for i in range(6)]
    print("Diffs: {}", [a - b for a, b in zip(baseline_vals, traffic_vals)])
    t_stat, p_paired = ttest_rel(baseline_vals, traffic_vals)
    print(f"Paired t-test (Baseline vs With Traffic) p-value: {p_paired:.10f}")

    # Position bars: 3 pairs per group, 2 bars per pair
    within_pair_spacing = 0.35
    between_pair_spacing = 0.8
    x_pos = []
    for pair_idx in range(6):
        pair_start = pair_idx * (2 * within_pair_spacing + between_pair_spacing)
        x_pos.append(pair_start)
        x_pos.append(pair_start + within_pair_spacing)

    fig, ax = plt.subplots(figsize=(14, 6))

    ax.bar(x_pos, rtt_flat, yerr=std_flat, capsize=5, color=bar_colors, alpha=0.8, error_kw={'elinewidth': 2}, width=0.3)

    # Set ticks at midpoint of each pair
    pair_midpoints = [(x_pos[i] + x_pos[i+1]) / 2 for i in range(0, len(x_pos), 2)]
    ax.set_xticks(pair_midpoints)
    ax.set_xticklabels(pairs, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Average RTT (ms)', fontsize=12, fontweight='bold')
    ax.set_title('RTT Comparison: Baseline vs With Traffic', fontsize=14, fontweight='bold', pad=16)

    legend_elements = [Patch(facecolor=col1, alpha=0.8, label='Baseline'),
                       Patch(facecolor=col2, alpha=0.8, label='With Traffic')]
    ax.legend(handles=legend_elements)

    # Add separators between location pairs
    for pair_idx in range(1, 6):
        sep_pos = pair_idx * (2 * within_pair_spacing + between_pair_spacing) - between_pair_spacing / 2
        ax.axvline(sep_pos, color='gray', linewidth=0.5, alpha=0.5, linestyle='--')

    ax.set_xlim(-0.5, max(x_pos) + 0.5)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig("avg_rtt_pair_comparison.png")
    plt.show()

def plot_throughput():
    fig, ax = plt.subplots(figsize=(10, 6))

    x_pos = np.arange(len(buffer_sizes))
    ax.bar(x_pos, throughput_receiver, color='#3b82f6', alpha=0.8, width=0.6)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(buffer_sizes)
    ax.set_xlabel('Receive Buffer Size (K)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Throughput (Mbps)', fontsize=12, fontweight='bold')
    ax.set_title('Throughput vs Buffer Size (Virginia -> Singapore)', fontsize=14, fontweight='bold', pad=16)

    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig("throughput_buffer_size.png")
    plt.show()

print_rtt(avg_rtt, std_dev, False)
print_rtt(avg_rtt_iperf, std_dev_iperf, True)

print_pair_rtt(list(zip(avg_rtt, avg_rtt_iperf)), list(zip(std_dev, std_dev_iperf)))
plot_throughput()
