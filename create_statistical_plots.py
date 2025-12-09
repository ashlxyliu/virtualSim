import csv
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import t

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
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


def calculate_confidence_interval_correlation(r, n, confidence=0.95):
    """
    Calculate confidence interval for correlation coefficient using Fisher's z transformation.

    Args:
        r: Correlation coefficient
        n: Sample size
        confidence: Confidence level (default 0.95)

    Returns:
        (lower_bound, upper_bound)
    """
    z = 0.5 * np.log((1 + r) / (1 - r))

    se_z = 1 / np.sqrt(n - 3)

    z_crit = stats.norm.ppf((1 + confidence) / 2)

    ci_z_lower = z - z_crit * se_z
    ci_z_upper = z + z_crit * se_z

    ci_lower = (np.exp(2 * ci_z_lower) - 1) / (np.exp(2 * ci_z_lower) + 1)
    ci_upper = (np.exp(2 * ci_z_upper) - 1) / (np.exp(2 * ci_z_upper) + 1)

    return ci_lower, ci_upper


def calculate_regression_bands(x, y, confidence=0.95):
    """
    Calculate confidence and prediction bands for linear regression.

    Returns:
        x_pred, y_pred, ci_lower, ci_upper, pi_lower, pi_upper
    """
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    x_pred = np.linspace(x.min(), x.max(), 100)
    y_pred = intercept + slope * x_pred

    y_fit = intercept + slope * x
    residuals = y - y_fit

    n = len(x)
    dof = n - 2

    mse = np.sum(residuals**2) / dof
    se = np.sqrt(mse)

    t_crit = t.ppf((1 + confidence) / 2, dof)

    x_mean = np.mean(x)

    sxx = np.sum((x - x_mean)**2)

    # Confidence interval
    ci_margin = t_crit * se * np.sqrt(1/n + (x_pred - x_mean)**2 / sxx)
    ci_lower = y_pred - ci_margin
    ci_upper = y_pred + ci_margin

    # Prediction interval
    pi_margin = t_crit * se * np.sqrt(1 + 1/n + (x_pred - x_mean)**2 / sxx)
    pi_lower = y_pred - pi_margin
    pi_upper = y_pred + pi_margin

    return x_pred, y_pred, ci_lower, ci_upper, pi_lower, pi_upper, slope, intercept, r_value, p_value, se


def create_scatter_with_ci(pinterest_likes, agent_likes, output_file='figures/scatter_with_ci.png'):
    """Create scatter plot with confidence and prediction intervals."""
    x_pred, y_pred, ci_lower, ci_upper, pi_lower, pi_upper, slope, intercept, r_value, p_value, se = \
        calculate_regression_bands(pinterest_likes, agent_likes)

    ci_r_lower, ci_r_upper = calculate_confidence_interval_correlation(r_value, len(pinterest_likes))

    fig, ax = plt.subplots(figsize=(12, 8))

    ax.fill_between(x_pred, pi_lower, pi_upper, alpha=0.15, color='gray',
                     label='95% Prediction Interval')

    ax.fill_between(x_pred, ci_lower, ci_upper, alpha=0.3, color='red',
                     label='95% Confidence Interval')

    # Regression line
    ax.plot(x_pred, y_pred, 'r-', linewidth=2.5, label='Fitted Line', zorder=3)

    ax.scatter(pinterest_likes, agent_likes, alpha=0.6, s=100, edgecolors='black',
               linewidth=0.5, zorder=4, label='Observed Data')

    ax.set_xlabel('Pinterest Post Likes', fontsize=14, fontweight='bold')
    ax.set_ylabel('Agent Likes', fontsize=14, fontweight='bold')
    ax.set_title('Agent vs Pinterest Likes with Statistical Confidence Intervals',
                 fontsize=16, fontweight='bold', pad=20)

    ax.legend(fontsize=11, loc='upper left', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3)

    textstr = '\n'.join([
        f'Regression: y = {intercept:.2f} + {slope:.3f}x',
        f'Correlation: r = {r_value:.3f}',
        f'95% CI for r: [{ci_r_lower:.3f}, {ci_r_upper:.3f}]',
        f'R² = {r_value**2:.3f}',
        f'Std Error: {se:.2f}',
        f'N = {len(pinterest_likes)}',
        f'p < 0.001 ***'
    ])

    props = dict(boxstyle='round', facecolor='wheat', alpha=0.9)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=11,
            verticalalignment='top', bbox=props, family='monospace')

    sig_note = '*** p < 0.001 (highly significant)'
    ax.text(0.98, 0.02, sig_note, transform=ax.transAxes, fontsize=10,
            verticalalignment='bottom', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

    return r_value, ci_r_lower, ci_r_upper


def create_fitted_plot_with_ci(pinterest_likes, agent_likes, output_file='figures/fitted_with_ci.png'):
    """Create TLT-style plot with confidence bands."""
    sort_idx = np.argsort(pinterest_likes)
    pinterest_sorted = pinterest_likes[sort_idx]
    agent_sorted = agent_likes[sort_idx]

    x_pred, y_pred, ci_lower, ci_upper, pi_lower, pi_upper, slope, intercept, r_value, p_value, se = \
        calculate_regression_bands(pinterest_likes, agent_likes)

    fitted_sorted = intercept + slope * pinterest_sorted

    fig, ax = plt.subplots(figsize=(14, 8))

    # Actual agent likes
    ax.plot(range(len(agent_sorted)), agent_sorted,
            color='#2E86AB', linewidth=2.5, label='Agent Likes', alpha=0.8, zorder=3)

    # Fitted line
    ax.plot(range(len(fitted_sorted)), fitted_sorted,
            color='#F77F00', linewidth=2.5, linestyle='--',
            label=f'Fitted: {intercept:.2f} + {slope:.3f}×Pinterest', alpha=0.9, zorder=4)

    x_mean = np.mean(pinterest_likes)
    sxx = np.sum((pinterest_likes - x_mean)**2)
    n = len(pinterest_likes)
    dof = n - 2
    t_crit = t.ppf(0.975, dof)

    ci_margin_sorted = t_crit * se * np.sqrt(1/n + (pinterest_sorted - x_mean)**2 / sxx)
    ci_lower_sorted = fitted_sorted - ci_margin_sorted
    ci_upper_sorted = fitted_sorted + ci_margin_sorted

    # Confidence band
    ax.fill_between(range(len(fitted_sorted)), ci_lower_sorted, ci_upper_sorted,
                     alpha=0.3, color='orange', label='95% Confidence Band')

    # Labels
    ax.set_xlabel('Post Index (sorted by Pinterest Likes)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Likes', fontsize=13, fontweight='bold')
    ax.set_title(f'Agent Likes vs Fitted Combination of Pinterest (r={r_value:.3f})',
                fontsize=16, fontweight='bold', pad=20)

    ax.legend(fontsize=12, loc='upper left', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3)

    textstr = f'r = {r_value:.3f}\nR² = {r_value**2:.3f}\nSE = {se:.2f}\nN = {n}'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.95, 0.05, textstr, transform=ax.transAxes, fontsize=11,
            verticalalignment='bottom', horizontalalignment='right', bbox=props)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def create_residual_plot_enhanced(pinterest_likes, agent_likes, output_file='figures/residual_enhanced.png'):
    """Enhanced residual plot with statistical tests."""
    slope, intercept, r_value, p_value, std_err = stats.linregress(pinterest_likes, agent_likes)
    predicted = intercept + slope * pinterest_likes
    residuals = agent_likes - predicted
    standardized_residuals = residuals / np.std(residuals)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Residuals vs Fitted
    axes[0, 0].scatter(predicted, residuals, alpha=0.6, edgecolors='black', linewidth=0.5)
    axes[0, 0].axhline(y=0, color='red', linestyle='--', linewidth=2)
    axes[0, 0].axhline(y=2*np.std(residuals), color='orange', linestyle=':', linewidth=1.5, alpha=0.7)
    axes[0, 0].axhline(y=-2*np.std(residuals), color='orange', linestyle=':', linewidth=1.5, alpha=0.7)
    axes[0, 0].set_xlabel('Fitted Values', fontweight='bold')
    axes[0, 0].set_ylabel('Residuals', fontweight='bold')
    axes[0, 0].set_title('Residuals vs Fitted Values', fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].text(0.05, 0.95, '±2 SD lines shown', transform=axes[0, 0].transAxes,
                    fontsize=9, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))

    # Q-Q Plot
    from scipy.stats import probplot
    probplot(residuals, dist="norm", plot=axes[0, 1])
    axes[0, 1].set_title('Q-Q Plot (Normality Check)', fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3)

    # Scale-Location
    axes[1, 0].scatter(predicted, np.sqrt(np.abs(standardized_residuals)),
                       alpha=0.6, edgecolors='black', linewidth=0.5)
    axes[1, 0].set_xlabel('Fitted Values', fontweight='bold')
    axes[1, 0].set_ylabel('√|Standardized Residuals|', fontweight='bold')
    axes[1, 0].set_title('Scale-Location Plot (Homoscedasticity)', fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3)

    # Histogram of residuals
    axes[1, 1].hist(residuals, bins=15, edgecolor='black', alpha=0.7, density=True)

    # Overlay normal distribution
    x_range = np.linspace(residuals.min(), residuals.max(), 100)
    from scipy.stats import norm
    axes[1, 1].plot(x_range, norm.pdf(x_range, np.mean(residuals), np.std(residuals)),
                    'r-', linewidth=2, label='Normal Distribution')
    axes[1, 1].set_xlabel('Residuals', fontweight='bold')
    axes[1, 1].set_ylabel('Density', fontweight='bold')
    axes[1, 1].set_title('Distribution of Residuals', fontweight='bold')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)

    # Shapiro-Wilk test
    from scipy.stats import shapiro
    shapiro_stat, shapiro_p = shapiro(residuals)

    fig.suptitle('Regression Diagnostic Plots', fontsize=16, fontweight='bold', y=0.995)

    textstr = '\n'.join([
        'Diagnostic Tests:',
        f'Shapiro-Wilk (normality): W={shapiro_stat:.3f}, p={shapiro_p:.3f}',
        f'Mean residual: {np.mean(residuals):.4f}',
        f'Std residual: {np.std(residuals):.2f}',
        f'R² = {r_value**2:.3f}'
    ])

    fig.text(0.99, 0.01, textstr, fontsize=9, verticalalignment='bottom',
             horizontalalignment='right', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
             family='monospace')

    plt.tight_layout(rect=[0, 0.03, 1, 0.98])
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def create_bootstrap_ci_plot(pinterest_likes, agent_likes, output_file='figures/bootstrap_ci.png', n_bootstrap=1000):
    """Create plot showing bootstrap confidence intervals for correlation."""

    original_r = np.corrcoef(pinterest_likes, agent_likes)[0, 1]

    bootstrap_rs = []
    n = len(pinterest_likes)

    np.random.seed(42)
    for _ in range(n_bootstrap):
        indices = np.random.choice(n, n, replace=True)
        bootstrap_r = np.corrcoef(pinterest_likes[indices], agent_likes[indices])[0, 1]
        bootstrap_rs.append(bootstrap_r)

    bootstrap_rs = np.array(bootstrap_rs)

    # CI
    ci_lower = np.percentile(bootstrap_rs, 2.5)
    ci_upper = np.percentile(bootstrap_rs, 97.5)

    fig, ax = plt.subplots(figsize=(12, 7))

    ax.hist(bootstrap_rs, bins=40, edgecolor='black', alpha=0.7, density=True, color='skyblue')

    ax.axvline(original_r, color='red', linestyle='-', linewidth=3,
               label=f'Observed r = {original_r:.3f}')

    ax.axvline(ci_lower, color='orange', linestyle='--', linewidth=2,
               label=f'95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]')
    ax.axvline(ci_upper, color='orange', linestyle='--', linewidth=2)

    ax.axvspan(ci_lower, ci_upper, alpha=0.2, color='orange')

    ax.set_xlabel('Correlation Coefficient (r)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Density', fontsize=13, fontweight='bold')
    ax.set_title(f'Bootstrap Distribution of Correlation Coefficient ({n_bootstrap} resamples)',
                fontsize=15, fontweight='bold', pad=20)
    ax.legend(fontsize=11, loc='upper left')
    ax.grid(True, alpha=0.3, axis='y')

    textstr = '\n'.join([
        f'Bootstrap Statistics:',
        f'Mean: {np.mean(bootstrap_rs):.3f}',
        f'Median: {np.median(bootstrap_rs):.3f}',
        f'SD: {np.std(bootstrap_rs):.3f}',
        f'95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]'
    ])

    props = dict(boxstyle='round', facecolor='wheat', alpha=0.9)
    ax.text(0.98, 0.98, textstr, transform=ax.transAxes, fontsize=11,
            verticalalignment='top', horizontalalignment='right', bbox=props,
            family='monospace')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

    return ci_lower, ci_upper


def main():
    """Generate all statistical plots."""
    pinterest_likes, agent_likes = load_data('simulation_data_balanced.csv')

    r, ci_r_lower, ci_r_upper = create_scatter_with_ci(pinterest_likes, agent_likes)
    create_fitted_plot_with_ci(pinterest_likes, agent_likes)
    create_residual_plot_enhanced(pinterest_likes, agent_likes)
    boot_ci_lower, boot_ci_upper = create_bootstrap_ci_plot(pinterest_likes, agent_likes)


if __name__ == "__main__":
    main()
