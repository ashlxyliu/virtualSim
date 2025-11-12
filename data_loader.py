"""
Utility for loading Pinterest data from external datasets.
This can be extended to load data from the Pinterest dataset repository.
"""
import json
from typing import List, Dict, Optional
from pathlib import Path


def load_pinterest_data(file_path: str) -> List[Dict]:
    """
    Load Pinterest data from a JSON file.
    
    Expected format (from Pinterest dataset):
    {
        "username": "...",
        "post_url": "...",
        "title": "...",
        "content": "...",
        "date": "...",
        "followers": ...,
        "likes": ...,
        "category": "..."
    }
    
    Returns a list of pin dictionaries.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Convert to our pin format
        pins = []
        if isinstance(data, list):
            for item in data:
                pins.append({
                    "title": item.get("title", "Untitled"),
                    "description": item.get("content", item.get("description", "")),
                    "category": item.get("category", "general"),
                    "likes": item.get("likes", 0),
                    "username": item.get("username", "unknown")
                })
        elif isinstance(data, dict):
            # Single item
            pins.append({
                "title": data.get("title", "Untitled"),
                "description": data.get("content", data.get("description", "")),
                "category": data.get("category", "general"),
                "likes": data.get("likes", 0),
                "username": data.get("username", "unknown")
            })
        
        return pins
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return []
    except json.JSONDecodeError:
        print(f"Invalid JSON in file: {file_path}")
        return []


def create_agent_from_pinterest_data(pins: List[Dict], agent_id: int, name: str) -> Optional['PinterestAgent']:
    """
    Create an agent based on Pinterest data by inferring interests from pins.
    
    Args:
        pins: List of pins from Pinterest data
        agent_id: ID for the agent
        name: Name for the agent
    
    Returns:
        PinterestAgent instance
    """
    from agent import PinterestAgent, AgentProfile
    
    if not pins:
        return None
    
    # Infer interests from categories and content
    categories = [pin.get("category", "").lower() for pin in pins if pin.get("category")]
    # Count category frequency
    category_counts = {}
    for cat in categories:
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    # Get top 3-4 interests
    top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:4]
    interests = [cat for cat, _ in top_categories if cat]
    
    # If no categories, use generic interests
    if not interests:
        interests = ["general", "pinterest"]
    
    profile = AgentProfile(
        name=name,
        interests=interests,
        personality=f"Pinterest user interested in {', '.join(interests)}",
        bio=f"Pinterest user with {len(pins)} pins"
    )
    
    return PinterestAgent(agent_id=agent_id, profile=profile)


# Example usage (commented out):
"""
# Load Pinterest data
pins = load_pinterest_data("./data/pinterest_sample.json")

# Create agent from data
agent = create_agent_from_pinterest_data(pins, agent_id=0, name="PinterestUser1")
"""

