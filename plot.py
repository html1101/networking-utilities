import matplotlib.pyplot as plt
import numpy as np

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

colors = ['#3b82f6', '#10b981', '#3b82f6', '#10b981', '#3b82f6', '#10b981']


def print_rtt(rtt, std, iperf):
    # Space out different directed pairs
    within_group_spacing = 0.8
    between_group_spacing = 1.6

    # Calculate y positions for 3 groups of 2 items each
    y_pos = []
    for group in range(3):
        group_start = group * (2 * within_group_spacing + between_group_spacing)
        y_pos.append(group_start)
        y_pos.append(group_start + within_group_spacing)

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.barh(y_pos, avg_rtt, xerr=std_dev, capsize=5, color=colors, alpha=0.8, error_kw={'elinewidth': 2}, height=0.7)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(pairs)
    ax.invert_yaxis()
    ax.set_xlabel('Average RTT (ms)', fontsize=12, fontweight='bold')
    ax.set_title(f'Average RTT Between EC2 Instances{" (with Reverse Traffic)" if iperf else ""}', fontsize=14, fontweight='bold', pad=16)

    # Add thick separator caps between groups (centered in the gap)
    for group in range(1, 3):  # 3 groups, so 2 separators
        sep_pos = (group - 0.5) * (2 * within_group_spacing + between_group_spacing) + within_group_spacing - 0.35
        ax.plot([0, 220], [sep_pos, sep_pos], color='gray', linewidth=0.5, alpha=0.5, solid_capstyle='butt')

    ax.set_ylim(max(y_pos) + 0.5, -0.5)
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(F"avg_rtt{"_perf" if iperf else ""}.png")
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
plot_throughput()
