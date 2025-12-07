"""
Test script: 100 Pinterest agents interact with real Pinterest posts.
Agents can only LIKE posts based on their interests.
No time steps - just a single evaluation of all posts.
Scaled version using real Pinterest user data from CSV.
"""
import csv
import json
from typing import List, Dict
from user_info import UserInfo
from agent import PinterestAgent
from csv_loader import create_agents_from_csv


class PinterestPost:
    """Represents a real Pinterest post from the dataset."""

    def __init__(self, post_id: str, title: str, content: str,
                 categories: List[str], hashtags: List[str],
                 original_likes: int):
        self.post_id = post_id
        self.title = title
        self.content = content
        self.categories = categories
        self.hashtags = hashtags
        self.original_likes = original_likes
        self.agent_likes = []  # Track which agents liked this post

    def add_like(self, agent_id: int, agent_name: str):
        """Add a like from an agent."""
        if agent_id not in [like['agent_id'] for like in self.agent_likes]:
            self.agent_likes.append({
                'agent_id': agent_id,
                'agent_name': agent_name
            })

    def get_like_count(self) -> int:
        """Get total number of agent likes."""
        return len(self.agent_likes)

    def __repr__(self):
        return f"Post({self.post_id[:8]}...): '{self.title[:50]}...'"


def load_posts_from_csv(csv_path: str, num_posts: int = 10) -> List[PinterestPost]:
    """Load Pinterest posts from CSV file."""
    posts = []

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for i, row in enumerate(reader):
                if i >= num_posts:
                    break

                # Parse categories (JSON array)
                try:
                    categories = json.loads(row['categories']) if row['categories'] != 'null' else []
                except:
                    categories = []

                # Parse hashtags (JSON array)
                try:
                    hashtags = json.loads(row['hashtags']) if row['hashtags'] != 'null' else []
                except:
                    hashtags = []

                # Get original likes
                try:
                    original_likes = int(row['likes']) if row['likes'] else 0
                except:
                    original_likes = 0

                post = PinterestPost(
                    post_id=row['post_id'],
                    title=row['title'],
                    content=row['content'],
                    categories=categories,
                    hashtags=hashtags,
                    original_likes=original_likes
                )
                posts.append(post)

        print(f"✓ Loaded {len(posts)} posts from CSV\n")
        return posts

    except FileNotFoundError:
        print(f"✗ Could not find CSV file: {csv_path}")
        return []


def create_test_agents() -> List[PinterestAgent]:
    """Create 4 sample Pinterest agents with distinct interests."""

    # Agent 1: Food & Cooking enthusiast
    user_info1 = UserInfo.from_agent_profile(
        name="Alex",
        description="Home cook passionate about creating delicious meals",
        interests=["cooking", "baking", "healthy recipes", "food photography", "recipe", "food"],
        personality="Creative and passionate about trying new recipes. Loves sharing cooking tips."
    )
    agent1 = PinterestAgent(agent_id=0, user_info=user_info1)

    # Agent 2: Travel & Photography enthusiast
    user_info2 = UserInfo.from_agent_profile(
        name="Sam",
        description="Travel blogger and adventure seeker",
        interests=["travel", "photography", "adventure", "destinations", "landscape", "explore"],
        personality="Adventurous and loves exploring new places. Enjoys sharing travel experiences."
    )
    agent2 = PinterestAgent(agent_id=1, user_info=user_info2)

    # Agent 3: Fashion & Aesthetic enthusiast
    user_info3 = UserInfo.from_agent_profile(
        name="Jordan",
        description="Fashion blogger and style enthusiast",
        interests=["fashion", "aesthetic", "style", "beauty", "outfit", "trendy"],
        personality="Trendy and style-conscious. Loves sharing outfit ideas and fashion tips."
    )
    agent3 = PinterestAgent(agent_id=2, user_info=user_info3)

    # Agent 4: Pets & DIY enthusiast (updated to match dataset)
    user_info4 = UserInfo.from_agent_profile(
        name="Casey",
        description="Pet lover and DIY craft enthusiast",
        interests=["pets", "dogs", "cats", "diy", "crafts", "animals", "pet care"],
        personality="Creative DIY enthusiast who loves pets and home projects."
    )
    agent4 = PinterestAgent(agent_id=3, user_info=user_info4)

    return [agent1, agent2, agent3, agent4]


def agent_should_like_post(agent: PinterestAgent, post: PinterestPost) -> bool:
    """
    Determine if an agent should like a post based on interest matching.
    Returns True if the post matches the agent's interests.
    Enhanced matching with keyword expansion.
    """
    # Get agent's interests
    agent_interests = agent.user_info.profile.get('other_info', {}).get('interests', [])

    # Combine post text for matching
    post_text = f"{post.title} {post.content}".lower()
    post_categories = [cat.lower() for cat in post.categories]
    post_hashtags = [tag.lower() for tag in post.hashtags]

    # Keyword expansion for better matching
    interest_keywords = {
        'cooking': ['cooking', 'recipe', 'food', 'bake', 'kitchen', 'culinary', 'meal', 'dish'],
        'travel': ['travel', 'trip', 'destination', 'adventure', 'journey', 'wanderlust'],
        'fashion': ['fashion', 'style', 'outfit', 'clothing', 'wardrobe', 'trendy'],
        'photography': ['photography', 'photo', 'picture', 'camera', 'shoot'],
        'beauty': ['beauty', 'makeup', 'cosmetic', 'skincare', 'nail'],
        'crafts': ['craft', 'diy', 'handmade', 'creative', 'project'],
        'nature': ['nature', 'garden', 'outdoor', 'plant', 'flower'],
        'aesthetic': ['aesthetic', 'vintage', 'elegant', 'cute', 'pastel', 'pretty'],
        'fitness': ['fitness', 'workout', 'health', 'exercise', 'wellness'],
        'decor': ['decor', 'interior', 'home', 'design', 'room'],
        'pets': ['pet', 'dog', 'cat', 'animal', 'puppy', 'kitten'],
        'art': ['art', 'artistic', 'painting', 'drawing', 'creative'],
    }

    # Check if any agent interest appears in post content, categories, or hashtags
    for interest in agent_interests:
        interest_lower = interest.lower()

        # Get expanded keywords for this interest
        keywords = interest_keywords.get(interest_lower, [interest_lower])

        for keyword in keywords:
            # Check in title/content
            if keyword in post_text:
                return True

            # Check in categories
            if any(keyword in cat for cat in post_categories):
                return True

            # Check in hashtags
            if any(keyword in tag for tag in post_hashtags):
                return True

    return False


def run_post_interaction_test(num_agents: int = 100, num_posts: int = 50):
    """Run the test: N agents interact with M posts."""

    print("="*80)
    print("PINTEREST POST INTERACTION TEST (SCALED)")
    print(f"{num_agents} Agents × {num_posts} Real Pinterest Posts")
    print("="*80 + "\n")

    # Load posts
    posts_csv = "./data/pinterest_posts.csv"
    posts = load_posts_from_csv(posts_csv, num_posts=num_posts)

    if not posts:
        print("✗ No posts loaded. Exiting.")
        return

    # Load agents from CSV
    print("Loading agents from Pinterest user data...")
    users_csv = "./data/pinterest_users.csv"
    agents = create_agents_from_csv(users_csv, num_agents=num_agents)

    if not agents:
        print("✗ No agents loaded. Exiting.")
        return

    print(f"\n✓ Created {len(agents)} agents from CSV\n")

    # Display interest distribution
    print("📊 AGENT INTEREST DISTRIBUTION:")
    print("-" * 80)
    interest_counts = {}
    for agent in agents:
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        for interest in interests:
            interest_counts[interest] = interest_counts.get(interest, 0) + 1

    # Show top 10 interests
    top_interests = sorted(interest_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    for interest, count in top_interests:
        print(f"  {interest}: {count} agents")
    print()

    # Display sample of posts
    print(f"📌 SAMPLE PINTEREST POSTS (showing 5 of {len(posts)}):")
    print("-" * 80)
    for i, post in enumerate(posts[:5], 1):
        print(f"{i}. [{post.post_id[:8]}...] {post.title[:60]}")
        print(f"   Original Likes: {post.original_likes}")
        if post.categories:
            print(f"   Categories: {', '.join(post.categories[:3])}")
    print()

    # Each agent evaluates each post
    print(f"🔄 RUNNING SIMULATION: {len(agents)} agents evaluating {len(posts)} posts...")
    print("-" * 80)

    # Process agents and track progress
    total_likes_given = 0
    for i, agent in enumerate(agents):
        likes_given = 0
        for post in posts:
            if agent_should_like_post(agent, post):
                post.add_like(agent.agent_id, agent.user_info.name)
                likes_given += 1

        total_likes_given += likes_given

        # Show progress every 20 agents
        if (i + 1) % 20 == 0:
            print(f"  ✓ Processed {i + 1}/{len(agents)} agents...")

    print(f"✓ All {len(agents)} agents evaluated {len(posts)} posts")
    print(f"✓ Total interactions: {total_likes_given} likes\n")

    # Display results
    print("="*80)
    print("INTERACTION RESULTS")
    print("="*80 + "\n")

    # Sort posts by number of agent likes (descending)
    posts_sorted = sorted(posts, key=lambda p: p.get_like_count(), reverse=True)

    print(f"📊 TOP 10 POSTS BY AGENT ENGAGEMENT:")
    print("-" * 80)

    for i, post in enumerate(posts_sorted[:10], 1):
        like_count = post.get_like_count()
        print(f"{i}. [{post.post_id[:8]}...] {post.title[:50]}")
        print(f"   Original Likes: {post.original_likes} | Agent Likes: {like_count}")

        if like_count > 0:
            # Show first 5 likers if many
            likers = [like['agent_name'] for like in post.agent_likes]
            if len(likers) > 5:
                print(f"   ❤️  {like_count} agents liked this (first 5: {', '.join(likers[:5])}, ...)")
            else:
                print(f"   ❤️  Liked by: {', '.join(likers)}")
        else:
            print(f"   😐 No agent likes")

        # Show categories
        if post.categories:
            print(f"   Categories: {', '.join(post.categories[:3])}")
        print()

    # Summary statistics
    print("="*80)
    print("SUMMARY STATISTICS")
    print("="*80)

    total_likes = sum(post.get_like_count() for post in posts)
    avg_likes = total_likes / len(posts) if posts else 0
    max_likes = max(p.get_like_count() for p in posts) if posts else 0
    min_likes = min(p.get_like_count() for p in posts) if posts else 0

    print(f"\n📊 ENGAGEMENT METRICS:")
    print(f"  Total Likes Given: {total_likes}")
    print(f"  Average Likes per Post: {avg_likes:.2f}")
    print(f"  Max Likes on Single Post: {max_likes}")
    print(f"  Min Likes on Single Post: {min_likes}")
    print(f"  Posts with ≥1 like: {sum(1 for p in posts if p.get_like_count() > 0)}/{len(posts)}")

    # Agent activity distribution
    agent_activity = []
    for agent in agents:
        likes = sum(1 for post in posts if agent.agent_id in [l['agent_id'] for l in post.agent_likes])
        agent_activity.append(likes)

    avg_agent_likes = sum(agent_activity) / len(agent_activity) if agent_activity else 0
    max_agent_likes = max(agent_activity) if agent_activity else 0
    min_agent_likes = min(agent_activity) if agent_activity else 0
    active_agents = sum(1 for likes in agent_activity if likes > 0)

    print(f"\n👥 AGENT ACTIVITY:")
    print(f"  Active Agents: {active_agents}/{len(agents)}")
    print(f"  Average Likes per Agent: {avg_agent_likes:.2f}")
    print(f"  Most Active Agent: {max_agent_likes} likes")
    print(f"  Least Active Agent: {min_agent_likes} likes")

    # Like distribution
    print(f"\n📈 LIKE DISTRIBUTION:")
    like_ranges = {
        '0 likes': sum(1 for p in posts if p.get_like_count() == 0),
        '1-5 likes': sum(1 for p in posts if 1 <= p.get_like_count() <= 5),
        '6-10 likes': sum(1 for p in posts if 6 <= p.get_like_count() <= 10),
        '11-20 likes': sum(1 for p in posts if 11 <= p.get_like_count() <= 20),
        '21+ likes': sum(1 for p in posts if p.get_like_count() > 20),
    }

    for range_name, count in like_ranges.items():
        percentage = (count / len(posts) * 100) if posts else 0
        print(f"  {range_name}: {count} posts ({percentage:.1f}%)")

    print("\n✅ Simulation complete!\n")


if __name__ == "__main__":
    # Run with 100 agents and 50 posts (configurable)
    import sys

    num_agents = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    num_posts = int(sys.argv[2]) if len(sys.argv) > 2 else 50

    run_post_interaction_test(num_agents=num_agents, num_posts=num_posts)
