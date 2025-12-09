"""
Analyze correlation between real Pinterest likes and simulated agent likes.
Identify issues and propose filtering/calibration strategies.
"""
import csv
import statistics

def analyze_correlation(data_file='simulation_data.csv'):
    """Analyze the correlation between real and simulated likes."""
    with open(data_file, 'r') as f:
        reader = csv.DictReader(f)
        data = list(reader)

    print("=" * 80)
    print("CORRELATION ANALYSIS: Real Pinterest Likes vs Simulated Agent Likes")
    print("=" * 80)
    print()

    original_likes = [int(row['original_likes']) for row in data]
    agent_likes = [int(row['agent_likes']) for row in data]

    print(f"Total posts analyzed: {len(data)}")
    print()

    print("REAL PINTEREST DATA:")
    print(f"  Mean likes: {statistics.mean(original_likes):.1f}")
    print(f"  Median likes: {statistics.median(original_likes):.1f}")
    print(f"  Min likes: {min(original_likes)}")
    print(f"  Max likes: {max(original_likes)}")
    print(f"  Std dev: {statistics.stdev(original_likes):.1f}")
    print()

    print("SIMULATED AGENT DATA:")
    print(f"  Mean likes: {statistics.mean(agent_likes):.1f}")
    print(f"  Median likes: {statistics.median(agent_likes):.1f}")
    print(f"  Min likes: {min(agent_likes)}")
    print(f"  Max likes: {max(agent_likes)}")
    print(f"  Std dev: {statistics.stdev(agent_likes):.1f}")
    print()

    n = len(original_likes)
    mean_x = statistics.mean(original_likes)
    mean_y = statistics.mean(agent_likes)

    numerator = sum((original_likes[i] - mean_x) * (agent_likes[i] - mean_y) for i in range(n))
    denominator_x = sum((original_likes[i] - mean_x) ** 2 for i in range(n))
    denominator_y = sum((agent_likes[i] - mean_y) ** 2 for i in range(n))

    correlation = numerator / (denominator_x ** 0.5 * denominator_y ** 0.5) if denominator_x and denominator_y else 0

    print(f"CORRELATION COEFFICIENT: {correlation:.3f}")
    print(f"  (1.0 = perfect positive correlation, 0.0 = no correlation, -1.0 = negative correlation)")
    print()

    print("EXTREME MISMATCHES:")
    print()

    # High real likes, low simulated likes
    print("Posts with HIGH real likes but LOW simulated likes:")
    print(f"{'Post ID':<25} {'Title':<40} {'Real':>6} {'Sim':>6}")
    print("-" * 80)
    mismatches_high_real = [(row['post_id'], row['title'], int(row['original_likes']), int(row['agent_likes']))
                            for row in data if int(row['original_likes']) > 20 and int(row['agent_likes']) < 20]
    for post_id, title, real, sim in sorted(mismatches_high_real, key=lambda x: x[2], reverse=True)[:5]:
        title_short = title[:40] if len(title) <= 40 else title[:37] + "..."
        print(f"{post_id:<25} {title_short:<40} {real:>6} {sim:>6}")
    print()

    # Low real likes, high simulated likes
    print("Posts with LOW real likes but HIGH simulated likes:")
    print(f"{'Post ID':<25} {'Title':<40} {'Real':>6} {'Sim':>6}")
    print("-" * 80)
    mismatches_low_real = [(row['post_id'], row['title'], int(row['original_likes']), int(row['agent_likes']))
                           for row in data if int(row['original_likes']) < 5 and int(row['agent_likes']) > 30]
    for post_id, title, real, sim in sorted(mismatches_low_real, key=lambda x: x[3], reverse=True)[:5]:
        title_short = title[:40] if len(title) <= 40 else title[:37] + "..."
        print(f"{post_id:<25} {title_short:<40} {real:>6} {sim:>6}")
    print()

    print("DISTRIBUTION ANALYSIS:")
    print()

    buckets = {
        '0-5 likes': ([row for row in data if int(row['original_likes']) <= 5]),
        '6-10 likes': ([row for row in data if 6 <= int(row['original_likes']) <= 10]),
        '11-20 likes': ([row for row in data if 11 <= int(row['original_likes']) <= 20]),
        '21-50 likes': ([row for row in data if 21 <= int(row['original_likes']) <= 50]),
        '51+ likes': ([row for row in data if int(row['original_likes']) > 50])
    }

    print(f"{'Real Like Range':<15} {'Count':>8} {'Avg Sim Likes':>15} {'Engagement %':>15}")
    print("-" * 60)

    for bucket_name, bucket_data in buckets.items():
        if bucket_data:
            count = len(bucket_data)
            avg_sim = statistics.mean([int(row['agent_likes']) for row in bucket_data])
            avg_engagement = statistics.mean([float(row['engagement_rate'].strip('%')) for row in bucket_data])
            print(f"{bucket_name:<15} {count:>8} {avg_sim:>15.1f} {avg_engagement:>14.1f}%")

    print()
    print("=" * 80)
    print("RECOMMENDATIONS:")
    print("=" * 80)
    print()

    if correlation < 0.3:
        print("⚠️  WEAK CORRELATION DETECTED")
        print()
        print("1. FILTER LOW-QUALITY POSTS:")
        print("   - Remove posts with < 10 original likes (likely spam/low-quality)")
        low_quality = len([r for r in data if int(r['original_likes']) < 10])
        print(f"   - This would remove {low_quality}/{len(data)} posts ({low_quality/len(data)*100:.1f}%)")
        print()

        print("2. CALIBRATE ENGAGEMENT RATES:")
        real_engagement_estimate = statistics.mean(original_likes) / 100  # Assume ~100 potential viewers
        sim_engagement = statistics.mean(agent_likes) / 100  # 100 agents
        print(f"   - Real engagement estimate: ~{real_engagement_estimate:.1f}%")
        print(f"   - Simulated engagement: {sim_engagement:.1f}%")
        print(f"   - Agents are {sim_engagement/real_engagement_estimate:.1f}x too generous with likes")
        print()
    else:
        print("✓ Correlation is acceptable")

    return correlation


if __name__ == "__main__":
    import sys
    data_file = sys.argv[1] if len(sys.argv) > 1 else 'simulation_data.csv'
    print(f"Analyzing: {data_file}\n")
    analyze_correlation(data_file)
