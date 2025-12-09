"""
Create a fitted combination plot similar to TLT vs Fitted US style.
Shows Pinterest likes vs Agent likes with fitted line and equation.
"""
import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

def load_data(csv_file='simulation_data_balanced.csv'):
    """Load simulation data."""
    pinterest_likes = []
    agent_likes = []

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            pinterest_likes.append(int(row['original_likes']))
            agent_likes.append(int(row['agent_likes']))

    return np.array(pinterest_likes), np.array(agent_likes)

def create_fitted_plot(pinterest_likes, agent_likes, output_file='figures/fitted_combination_plot.png'):
    """Create TLT-style fitted combination plot."""
    sort_idx = np.argsort(pinterest_likes)
    pinterest_sorted = pinterest_likes[sort_idx]
    agent_sorted = agent_likes[sort_idx]

    slope, intercept, r_value, p_value, std_err = stats.linregress(pinterest_likes, agent_likes)
    fitted_values = intercept + slope * pinterest_sorted

    fig, ax = plt.subplots(figsize=(14, 8))

    ax.plot(range(len(agent_sorted)), agent_sorted,
            color='#2E86AB', linewidth=2, label='Agent Likes', alpha=0.8)

    ax.plot(range(len(fitted_values)), fitted_values,
            color='#F77F00', linewidth=2, linestyle='--',
            label=f'Fitted: {intercept:.2f} + {slope:.3f}*Pinterest', alpha=0.9)

    ax.set_xlabel('Post Index (sorted by Pinterest Likes)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Likes', fontsize=13, fontweight='bold')
    ax.set_title(f'Agent Likes vs Fitted Combination of Pinterest (r={r_value:.3f})',
                fontsize=16, fontweight='bold', pad=20)

    ax.legend(fontsize=12, loc='upper left', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)

    textstr = f'Correlation: r = {r_value:.3f}\nR² = {r_value**2:.3f}\nSlope = {slope:.3f}\nIntercept = {intercept:.2f}\nN = {len(pinterest_likes)}'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.98, 0.02, textstr, transform=ax.transAxes, fontsize=11,
            verticalalignment='bottom', horizontalalignment='right', bbox=props)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

    return slope, intercept, r_value, p_value


def create_dual_axis_plot(pinterest_likes, agent_likes, output_file='figures/dual_axis_plot.png'):
    """Create plot with dual y-axes showing both scales."""
    sort_idx = np.argsort(pinterest_likes)
    pinterest_sorted = pinterest_likes[sort_idx]
    agent_sorted = agent_likes[sort_idx]

    slope, intercept, r_value, p_value, std_err = stats.linregress(pinterest_likes, agent_likes)
    fitted_values = intercept + slope * pinterest_sorted

    fig, ax1 = plt.subplots(figsize=(14, 8))

    color1 = '#2E86AB'
    ax1.set_xlabel('Post Index (sorted by Pinterest Likes)', fontsize=13, fontweight='bold')
    ax1.set_ylabel('Agent Likes', fontsize=13, fontweight='bold', color=color1)
    ax1.plot(range(len(agent_sorted)), agent_sorted,
            color=color1, linewidth=2.5, label='Agent Likes', alpha=0.9)
    ax1.plot(range(len(fitted_values)), fitted_values,
            color=color1, linewidth=2, linestyle='--',
            label='Fitted Agent Likes', alpha=0.7)
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.legend(loc='upper left', fontsize=11)
    ax1.grid(True, alpha=0.3)

    ax2 = ax1.twinx()
    color2 = '#F77F00'
    ax2.set_ylabel('Pinterest Likes', fontsize=13, fontweight='bold', color=color2)
    ax2.plot(range(len(pinterest_sorted)), pinterest_sorted,
            color=color2, linewidth=2, alpha=0.6, label='Pinterest Likes')
    ax2.tick_params(axis='y', labelcolor=color2)
    ax2.legend(loc='upper right', fontsize=11)

    plt.title(f'Agent Likes vs Pinterest Likes with Fitted Line (r={r_value:.3f})',
             fontsize=16, fontweight='bold', pad=20)

    equation_text = f'Fitted: Agent = {intercept:.2f} + {slope:.3f} × Pinterest'
    ax1.text(0.5, 0.95, equation_text, transform=ax1.transAxes,
            fontsize=13, verticalalignment='top', horizontalalignment='center',
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

    fig.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def create_overlay_plot(pinterest_likes, agent_likes, output_file='figures/overlay_plot.png'):
    """Create plot with both series overlaid on same scale (normalized)."""
    indices = np.arange(len(pinterest_likes))

    pinterest_norm = (pinterest_likes - pinterest_likes.min()) / (pinterest_likes.max() - pinterest_likes.min()) * 100
    agent_norm = (agent_likes - agent_likes.min()) / (agent_likes.max() - agent_likes.min()) * 100

    slope, intercept, r_value, p_value, std_err = stats.linregress(pinterest_likes, agent_likes)

    # Create fitted values (normalized)
    fitted_agent = intercept + slope * pinterest_likes
    fitted_norm = (fitted_agent - fitted_agent.min()) / (fitted_agent.max() - fitted_agent.min()) * 100

    fig, ax = plt.subplots(figsize=(14, 8))

    ax.plot(indices, agent_norm,
            color='#2E86AB', linewidth=2, label='Agent Likes (normalized)', alpha=0.8)
    ax.plot(indices, fitted_norm,
            color='#F77F00', linewidth=2, linestyle='--',
            label=f'Fitted: {intercept:.2f} + {slope:.3f}×Pinterest', alpha=0.9)

    ax.set_xlabel('Post Index', fontsize=13, fontweight='bold')
    ax.set_ylabel('Normalized Scale (0-100)', fontsize=13, fontweight='bold')
    ax.set_title(f'Agent Likes vs Fitted Combination of Pinterest (r={r_value:.3f})',
                fontsize=16, fontweight='bold', pad=20)

    ax.legend(fontsize=12, loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
    ax.set_ylim(-5, 105)

    textstr = f'Original Data:\nPinterest: {pinterest_likes.min()}-{pinterest_likes.max()} (μ={pinterest_likes.mean():.1f})\nAgent: {agent_likes.min()}-{agent_likes.max()} (μ={agent_likes.mean():.1f})\n\nCorrelation: r = {r_value:.3f}\nR² = {r_value**2:.3f}'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def main():
    """Generate fitted combination plots."""
    pinterest_likes, agent_likes = load_data('simulation_data_balanced.csv')

    slope, intercept, r_value, p_value = create_fitted_plot(pinterest_likes, agent_likes)
    create_dual_axis_plot(pinterest_likes, agent_likes)
    create_overlay_plot(pinterest_likes, agent_likes)


if __name__ == "__main__":
    main()
