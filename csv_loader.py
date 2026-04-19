"""
Load Pinterest user data from CSV format.
"""
import csv
import json
import re
from typing import List, Dict, Optional
from pathlib import Path
from agent import PinterestAgent
from user_info import UserInfo


def extract_interests_from_bio(bio: str) -> List[str]:
    """Extract interests from bio text."""
    if not bio:
        return []

    interest_keywords = {
        'fashion': ['fashion', 'style', 'outfit', 'clothing', 'wardrobe'],
        'cooking': ['cooking', 'recipe', 'food', 'bake', 'kitchen', 'culinary'],
        'travel': ['travel', 'wanderlust', 'adventure', 'destination', 'trip', 'journey'],
        'photography': ['photography', 'photo', 'picture', 'camera', 'shoot'],
        'beauty': ['beauty', 'makeup', 'cosmetic', 'skincare', 'nail'],
        'crafts': ['craft', 'diy', 'art', 'creative', 'handmade'],
        'nature': ['nature', 'garden', 'outdoor', 'plant', 'flower'],
        'aesthetic': ['aesthetic', 'vintage', 'elegant', 'cute', 'pastel', 'girly'],
        'fitness': ['fitness', 'workout', 'health', 'exercise', 'wellness'],
        'decor': ['decor', 'interior', 'home', 'design', 'room'],
        'pets': ['pet', 'dog', 'cat', 'puppy', 'kitten', 'animal', 'fur baby', 'paw']
    }

    bio_lower = bio.lower()
    found_interests = []

    for interest, keywords in interest_keywords.items():
        if any(keyword in bio_lower for keyword in keywords):
            found_interests.append(interest)

    return found_interests


def extract_interests_from_boards(saved_boards: str) -> List[str]:
    """Extract interests from board names."""
    if not saved_boards:
        return []

    interests = []

    # Try to parse JSON-like structure
    try:
        # Clean up the string
        boards_str = saved_boards.replace('""', '"')
        boards = json.loads(boards_str)

        for board in boards:
            board_name = board.get('name', '').lower()
            # Extract keywords from board names
            if 'fashion' in board_name or 'style' in board_name or 'outfit' in board_name:
                interests.append('fashion')
            if 'cooking' in board_name or 'recipe' in board_name or 'food' in board_name:
                interests.append('cooking')
            if 'travel' in board_name or 'adventure' in board_name or 'trip' in board_name:
                interests.append('travel')
            if 'photo' in board_name or 'picture' in board_name or 'camera' in board_name:
                interests.append('photography')
            if 'beauty' in board_name or 'makeup' in board_name or 'cosmetic' in board_name:
                interests.append('beauty')
            if 'craft' in board_name or 'diy' in board_name or 'handmade' in board_name:
                interests.append('crafts')
            if 'nature' in board_name or 'garden' in board_name or 'plant' in board_name:
                interests.append('nature')
            if 'aesthetic' in board_name or 'vintage' in board_name or 'elegant' in board_name:
                interests.append('aesthetic')
            if 'fitness' in board_name or 'workout' in board_name or 'exercise' in board_name:
                interests.append('fitness')
            if 'decor' in board_name or 'home' in board_name or 'interior' in board_name:
                interests.append('decor')
            if any(word in board_name for word in ['pet', 'dog', 'cat', 'puppy', 'kitten', 'animal', 'grooming']):
                interests.append('pets')
    except:
        saved_lower = saved_boards.lower()
        if 'fashion' in saved_lower:
            interests.append('fashion')
        if 'cooking' in saved_lower or 'recipe' in saved_lower:
            interests.append('cooking')
        if 'travel' in saved_lower:
            interests.append('travel')
        if any(word in saved_lower for word in ['pet', 'dog', 'cat', 'puppy', 'kitten', 'animal']):
            interests.append('pets')

    return interests


def load_pinterest_csv(file_path: str) -> List[Dict]:
    """
    Load Pinterest user data from CSV file.
    
    Args:
        file_path: Path to CSV file
    
    Returns:
        List of user dictionaries
    """
    users = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                users.append(row)
        
        print(f"✓ Loaded {len(users)} users from CSV")
        return users
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return []
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return []


def create_agent_from_csv_row(row: Dict, agent_id: int, ollama_client=None) -> PinterestAgent:
    """
    Create a PinterestAgent from a CSV row.

    Args:
        row: Dictionary from CSV row
        agent_id: ID for the agent
        ollama_client: Optional OllamaClient instance

    Returns:
        PinterestAgent instance
    """
    name = row.get('name', f'User {agent_id}')
    nickname = row.get('nickname', '')
    bio = row.get('bio', '')
    saved_boards = row.get('saved', '')
    
    # Extract interests from bio and boards
    bio_interests = extract_interests_from_bio(bio)
    board_interests = extract_interests_from_boards(saved_boards)
    
    # Combine and deduplicate interests
    all_interests = list(set(bio_interests + board_interests))
    
    if not all_interests:
        # Assign diverse default interests to avoid duplicates
        import hashlib
        # Use name hash to deterministically assign varied interests
        hash_val = int(hashlib.md5(name.encode()).hexdigest(), 16) % 10
        default_interest_sets = [
            ['travel', 'adventure', 'photography'],
            ['cooking', 'recipes', 'food'],
            ['fashion', 'style', 'beauty'],
            ['home_decor', 'interior_design', 'diy'],
            ['art', 'creative', 'crafts'],
            ['nature', 'gardening', 'plants'],
            ['wellness', 'fitness', 'health'],
            ['books', 'reading', 'literature'],
            ['tech', 'gadgets', 'innovation'],
            ['music', 'entertainment', 'hobbies']
        ]
        all_interests = default_interest_sets[hash_val % len(default_interest_sets)]
    
    # Create personality from bio
    personality = bio[:100] if bio else f"Pinterest user interested in {', '.join(all_interests[:3])}"
    
    # Create UserInfo
    profile_dict = {
        "nodes": [],
        "edges": [],
        "other_info": {
            "user_profile": personality,
            "interests": all_interests[:5]
        }
    }
    
    user_info = UserInfo(
        name=name or nickname or f"User {agent_id}",
        description=bio[:200] if bio else f"Pinterest user with interests in {', '.join(all_interests)}",
        profile=profile_dict,
        recsys_type="pinterest"
    )

    # Create agent with UserInfo
    return PinterestAgent(agent_id=agent_id, user_info=user_info, ollama_client=ollama_client)


def create_agents_from_csv(csv_path: str, num_agents: Optional[int] = None) -> List[PinterestAgent]:
    """
    Create multiple agents from CSV file.
    
    Args:
        csv_path: Path to CSV file
        num_agents: Number of agents to create (None = all)
    
    Returns:
        List of PinterestAgent instances
    """
    users = load_pinterest_csv(csv_path)
    
    if not users:
        return []
    
    if num_agents:
        users = users[:num_agents]
    
    agents = []
    for i, user in enumerate(users):
        agent = create_agent_from_csv_row(user, agent_id=i)
        agents.append(agent)
        other_info = agent.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        print(f"  ✓ Created Agent {i}: {agent.user_info.name} - {', '.join(interests)}")
    
    return agents

