"""
Hybrid Recommendation System for Pinterest Simulation.
Combines interest-based filtering with social graph influence.
Based on OASIS patterns + real Pinterest recommendation logic.
"""
from typing import List, Dict, Tuple
import random


def initialize_social_graph(agents, avg_follows_per_agent: int = 10):
    """
    Initialize social connections between agents based on interest similarity.
    Agents follow others with similar interests (realistic Pinterest behavior).

    Args:
        agents: List of PinterestAgent objects
        avg_follows_per_agent: Average number of users each agent follows
    """
    print(f"🔗 Initializing social graph ({avg_follows_per_agent} follows per agent)...")

    for agent in agents:
        # Calculate similarity with all other agents
        similarities = []
        for other_agent in agents:
            if other_agent.agent_id == agent.agent_id:
                continue

            # Calculate interest overlap
            agent_interests = set(agent.user_info.profile.get('other_info', {}).get('interests', []))
            other_interests = set(other_agent.user_info.profile.get('other_info', {}).get('interests', []))

            if len(agent_interests) == 0 or len(other_interests) == 0:
                similarity = 0
            else:
                # Jaccard similarity
                intersection = len(agent_interests & other_interests)
                union = len(agent_interests | other_interests)
                similarity = intersection / union if union > 0 else 0

            similarities.append((similarity, other_agent.agent_id))

        # Sort by similarity and follow top N agents
        similarities.sort(reverse=True)
        num_to_follow = min(avg_follows_per_agent, len(similarities))

        # Follow most similar agents with some randomness
        # 70% most similar, 30% random for discovery
        num_similar = int(num_to_follow * 0.7)
        num_random = num_to_follow - num_similar

        # Add most similar
        for i in range(num_similar):
            agent.following.append(similarities[i][1])

        # Add some random follows for diversity
        remaining = [s[1] for s in similarities[num_similar:]]
        if remaining:
            random_follows = random.sample(remaining, min(num_random, len(remaining)))
            agent.following.extend(random_follows)

    # Calculate stats
    total_follows = sum(len(agent.following) for agent in agents)
    avg_follows = total_follows / len(agents) if agents else 0
    print(f"  ✓ Social graph initialized: {total_follows} total connections, {avg_follows:.1f} avg per agent\n")


def assign_posts_to_creators(posts, agents):
    """
    Assign each post to a random agent as the creator.
    This creates a realistic content ecosystem where agents create posts.

    Args:
        posts: List of PinterestPost objects
        agents: List of PinterestAgent objects
    """
    print(f"👤 Assigning {len(posts)} posts to {len(agents)} creators...")

    for post in posts:
        # Randomly assign a creator
        creator = random.choice(agents)
        post.creator_id = creator.agent_id
        post.creator_name = creator.user_info.name

    # Calculate stats
    posts_per_creator = {}
    for post in posts:
        posts_per_creator[post.creator_id] = posts_per_creator.get(post.creator_id, 0) + 1

    avg_posts = len(posts) / len(agents)
    max_posts = max(posts_per_creator.values())
    print(f"  ✓ Posts assigned: {avg_posts:.1f} avg per creator, {max_posts} max\n")


def calculate_interest_match_score(agent, post) -> float:
    """
    Calculate how well a post matches an agent's interests.
    Uses weighted interests (from interest evolution).

    Args:
        agent: PinterestAgent
        post: PinterestPost

    Returns:
        Score from 0.0 to 1.0
    """
    if not post.categories:
        return 0.0

    # Get agent's weighted interests
    interest_weights = agent.interest_weights
    post_categories_lower = [cat.lower() for cat in post.categories]
    post_text = f"{post.title} {post.content}".lower()

    total_score = 0.0
    max_possible_score = 0.0

    for interest, weight in interest_weights.items():
        interest_lower = interest.lower()
        max_possible_score += weight

        # Check if interest matches post
        matched = False

        # Check in categories
        if any(interest_lower in cat for cat in post_categories_lower):
            matched = True

        # Check in title/content
        if interest_lower in post_text:
            matched = True

        if matched:
            total_score += weight

    # Normalize to 0-1
    return total_score / max_possible_score if max_possible_score > 0 else 0.0


def recommend_posts_hybrid(agent, all_posts, agents_dict, num_recs: int = 20,
                           interest_weight: float = 0.5,
                           social_weight: float = 0.3,
                           popularity_weight: float = 0.2) -> List:
    """
    Hybrid recommendation: Interest + Social + Popularity.

    This is the core recommendation algorithm that mimics real Pinterest:
    - Shows posts matching your interests (content-based)
    - Boosts posts from people you follow (social filtering)
    - Includes some popular/trending posts (discovery)

    Args:
        agent: PinterestAgent to generate recommendations for
        all_posts: List of all available PinterestPost objects
        agents_dict: Dict mapping agent_id -> agent (for looking up creators)
        num_recs: Number of posts to recommend
        interest_weight: Weight for interest matching (default 0.5)
        social_weight: Weight for social connections (default 0.3)
        popularity_weight: Weight for popularity (default 0.2)

    Returns:
        List of recommended PinterestPost objects (top N)
    """
    scored_posts = []

    # Find max likes for normalization
    max_likes = max(post.original_likes for post in all_posts) if all_posts else 1
    max_likes = max(max_likes, 1)  # Avoid division by zero

    for post in all_posts:
        score = 0.0

        # 1. INTEREST MATCHING (50% by default)
        interest_score = calculate_interest_match_score(agent, post)
        score += interest_weight * interest_score

        # 2. SOCIAL INFLUENCE (30% by default)
        # Boost posts from creators the agent follows
        if hasattr(post, 'creator_id') and post.creator_id in agent.following:
            score += social_weight * 1.0  # Full social boost

        # 3. POPULARITY (20% by default)
        # Boost trending posts (normalized by max likes)
        popularity_score = post.original_likes / max_likes
        score += popularity_weight * popularity_score

        scored_posts.append((score, post))

    # Sort by score (highest first) and return top N
    scored_posts.sort(key=lambda x: x[0], reverse=True)

    # Return just the posts (not the scores)
    return [post for score, post in scored_posts[:num_recs]]


def calculate_recommendation_stats(agent, recommended_posts) -> Dict:
    """
    Calculate statistics about the recommended feed.
    Useful for debugging and understanding recommendation quality.

    Args:
        agent: PinterestAgent
        recommended_posts: List of recommended posts

    Returns:
        Dict with stats (interest_matches, social_posts, avg_popularity)
    """
    interest_matches = 0
    social_posts = 0
    total_likes = 0

    for post in recommended_posts:
        # Count interest matches
        if calculate_interest_match_score(agent, post) > 0.3:
            interest_matches += 1

        # Count social posts
        if hasattr(post, 'creator_id') and post.creator_id in agent.following:
            social_posts += 1

        total_likes += post.original_likes

    return {
        'total_recommended': len(recommended_posts),
        'interest_matches': interest_matches,
        'interest_match_rate': interest_matches / len(recommended_posts) if recommended_posts else 0,
        'social_posts': social_posts,
        'social_rate': social_posts / len(recommended_posts) if recommended_posts else 0,
        'avg_popularity': total_likes / len(recommended_posts) if recommended_posts else 0
    }
