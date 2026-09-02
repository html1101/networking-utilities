import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

# Average RTT for each website and their distance
websites = {
    "naver.com": (291.171, 22.34000),
    "linkedin.com": (781.165, 27.66000),
    "ed.ac.uk": (3497.170, 152.64286),
    "github.com": (2260.481, 26.92000),
    "adex.genyo.es": (3983.627, 174.00000),
    "nvidia.com": (312.684, 25.44000),
    "metapub.org": (2133.908, 80.05333),
    "beeminder.com": (289.342, 24.06667),
    "uottawa.ca": (223.656, 17.26667),
    "cern.ch": (4126.849, 168.66667),
    "baidu.com": (6938.133, 305.80000),
    "yandex.ru": (4853.721, 211.93333),
    "gov.uk": (475.523, 24.9066),
}
website_names = list(websites.keys())
distances, rtt = zip(*websites.values())
print(distances, rtt)

col1 = '#3b82f6'
col2 = '#10b981'


def print_rtt(distances, rtt):
    # Space out different directed pairs
    within_group_spacing = 0.8
    between_group_spacing = 1.6

    # Calculate x positions for 3 groups of 2 items each
    # x_pos = []
    # for group in range(len(websites)):
    #     group_start = group * (2 * within_group_spacing + between_group_spacing)
    #     x_pos.append(group_start)
    #     x_pos.append(group_start + within_group_spacing)

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.scatter(distances, rtt, color=col1, alpha=0.8, s=50)
    for website, xy in zip(website_names, zip(distances, rtt)):
        ax.annotate(website, xy=xy, xytext=(8, 8), textcoords='offset points',
                    fontsize=6, bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7),
                    arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', lw=0.5))


    ax.set_ylabel('Average RTT (ms)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Domain Distance (mi)', fontsize=12, fontweight='bold')
    ax.set_title(f'Average RTT by Domain Distance', fontsize=14, fontweight='bold', pad=16)

    # ax.set_xlim(-0.5, max(x_pos) + 0.5)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(f"geodistance_rtt_labeled.png")
    plt.show()

print_rtt(distances, rtt)
