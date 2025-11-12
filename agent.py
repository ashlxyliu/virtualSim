"""
Pinterest Agent - Represents a Pinterest user with interests and personality.
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
import openai
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AgentProfile:
    """Profile for a Pinterest agent."""
    name: str
    interests: List[str]
    personality: str  # Brief description of personality traits
    bio: str  # Short bio


class PinterestAgent:
    """An agent that simulates a Pinterest user."""
    
    def __init__(self, agent_id: int, profile: AgentProfile):
        self.agent_id = agent_id
        self.profile = profile
        self.following: List[int] = []  # IDs of agents this agent follows
        self.followers: List[int] = []  # IDs of agents following this agent
        self.liked_pins: List[str] = []  # IDs of pins this agent liked
        self.created_pins: List[str] = []  # IDs of pins this agent created
        self.comments: Dict[str, List[str]] = {}  # pin_id -> list of comments
        
        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        self.client = openai.OpenAI(api_key=api_key)
    
    def decide_action(self, available_pins: List[Dict], other_agents: List['PinterestAgent']) -> Dict:
        """
        Decide what action to take based on available content and agent's interests.
        
        Args:
            available_pins: List of available pins with structure:
                {'pin_id': str, 'creator_id': int, 'title': str, 'description': str, 'likes': int}
            other_agents: List of other agents in the simulation
        
        Returns:
            Dict with action type and parameters
        """
        # Build context about the agent
        context = f"""
        You are {self.profile.name}, a Pinterest user with the following profile:
        - Interests: {', '.join(self.profile.interests)}
        - Personality: {self.profile.personality}
        - Bio: {self.profile.bio}
        
        You are browsing Pinterest and can see the following pins:
        """
        
        for i, pin in enumerate(available_pins[:5]):  # Limit to top 5 for context
            context += f"\n{i+1}. Pin by Agent {pin['creator_id']}: '{pin['title']}' - {pin['description']} (Likes: {pin['likes']})"
        
        context += "\n\nWhat would you like to do? You can:"
        context += "\n1. CREATE_PIN - Create a new pin about something you're interested in"
        context += "\n2. LIKE_PIN - Like a pin that interests you (specify pin_id)"
        context += "\n3. COMMENT - Comment on a pin (specify pin_id and comment)"
        context += "\n4. FOLLOW - Follow another user (specify agent_id)"
        context += "\n5. DO_NOTHING - Just browse without taking action"
        
        context += "\n\nRespond in JSON format: {\"action\": \"ACTION_TYPE\", \"pin_id\": \"...\" (if applicable), \"agent_id\": ... (if applicable), \"title\": \"...\" (if creating pin), \"description\": \"...\" (if creating pin), \"comment\": \"...\" (if commenting)}"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a Pinterest user making decisions about what content to interact with. Always respond with valid JSON."},
                    {"role": "user", "content": context}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            import json
            decision = json.loads(response.choices[0].message.content)
            return decision
            
        except Exception as e:
            print(f"Error in agent decision: {e}")
            return {"action": "DO_NOTHING"}
    
    def create_pin(self, title: str, description: str) -> Dict:
        """Generate pin content based on agent's interests."""
        prompt = f"""
        You are {self.profile.name}, a Pinterest user with interests in: {', '.join(self.profile.interests)}
        Your personality: {self.profile.personality}
        
        Create a Pinterest pin with:
        - Title: {title if title else 'something related to your interests'}
        - Description: {description if description else 'an engaging description'}
        
        Make it authentic to your interests and personality. Respond in JSON:
        {{"title": "...", "description": "..."}}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You create Pinterest pins. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            
            import json
            pin_content = json.loads(response.choices[0].message.content)
            return {
                "title": pin_content.get("title", title),
                "description": pin_content.get("description", description)
            }
        except Exception as e:
            print(f"Error creating pin: {e}")
            return {"title": title or "Untitled Pin", "description": description or "No description"}
    
    def generate_comment(self, pin: Dict) -> str:
        """Generate a comment on a pin based on agent's interests."""
        prompt = f"""
        You are {self.profile.name}, a Pinterest user with interests in: {', '.join(self.profile.interests)}
        Your personality: {self.profile.personality}
        
        You just saw this pin:
        Title: {pin['title']}
        Description: {pin['description']}
        
        Write a brief, authentic comment (1-2 sentences) that this user would make.
        Just return the comment text, nothing else.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You write Pinterest comments. Be brief and authentic."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating comment: {e}")
            return "Nice pin!"

