"""
UserInfo class - Encapsulates agent identity and personality (OASIS pattern).
Simplified version for Pinterest simulation.
"""
from typing import Dict, List, Optional


class UserInfo:
    """
    Encapsulates agent identity and personality information.
    Similar to OASIS UserInfo but simplified for our use case.
    """
    
    def __init__(self, name: str, description: str, profile: Dict, recsys_type: str = "pinterest"):
        """
        Initialize UserInfo.
        
        Args:
            name: Agent's name/username
            description: Agent's bio/description
            profile: Dictionary with personality info (interests, personality traits, etc.)
            recsys_type: Type of platform (default: "pinterest")
        """
        self.name = name
        self.description = description
        self.profile = profile  # Dict with "nodes", "edges", "other_info"
        self.recsys_type = recsys_type
    
    def to_system_message(self) -> str:
        """
        Convert UserInfo to system message for LLM (OASIS pattern).
        This defines the agent's personality and behavior.
        """
        other_info = self.profile.get("other_info", {})
        user_profile = other_info.get("user_profile", "")
        interests = other_info.get("interests", [])
        
        system_message = f"""# OBJECTIVE
You're a Pinterest user, and I'll present you with some pins. After you see the pins, choose some actions from the following functions.

# SELF-DESCRIPTION
Your actions should be consistent with your self-description and personality.

Your name is {self.name}.

Your description: {self.description}

Your personality: {user_profile}

Your interests: {', '.join(interests) if interests else 'general'}

# RESPONSE METHOD
Please respond in JSON format with your action decision."""
        
        return system_message
    
    def to_custom_system_message(self, template: str) -> str:
        """
        Generate system message from custom template (OASIS pattern).
        
        Args:
            template: Template string with placeholders like {name}, {description}, etc.
        """
        other_info = self.profile.get("other_info", {})
        user_profile = other_info.get("user_profile", "")
        interests = other_info.get("interests", [])
        
        return template.format(
            name=self.name,
            description=self.description,
            user_profile=user_profile,
            interests=', '.join(interests) if interests else 'general'
        )
    
    @classmethod
    def from_agent_profile(cls, name: str, description: str, interests: List[str], 
                          personality: str, recsys_type: str = "pinterest") -> 'UserInfo':
        """
        Create UserInfo from simple agent profile (for backward compatibility).
        
        Args:
            name: Agent name
            description: Bio/description
            interests: List of interests
            personality: Personality description
            recsys_type: Platform type
        """
        profile = {
            "nodes": [],
            "edges": [],
            "other_info": {
                "user_profile": personality,
                "interests": interests
            }
        }
        
        return cls(name=name, description=description, profile=profile, recsys_type=recsys_type)

