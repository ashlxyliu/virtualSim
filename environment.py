"""
Pinterest Simulation Environment - Manages agents and their interactions.
"""
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from agent import PinterestAgent
from action_types import Action, ActionType
from agent_graph import AgentGraph
from action import PinterestAction


@dataclass
class Pin:
    """Represents a Pinterest pin."""
    pin_id: str
    creator_id: int
    title: str
    description: str
    likes: int = 0
    comments: List[Dict] = field(default_factory=list)  # List of {"agent_id": int, "comment": str}
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class PinterestEnvironment:
    """Environment that manages the Pinterest simulation (OASIS-inspired)."""

    def __init__(self, agents: List[PinterestAgent], agent_graph: Optional[AgentGraph] = None):
        """
        Initialize environment.

        Args:
            agents: List of agents
            agent_graph: Optional AgentGraph (will create one if not provided)
        """
        # Create or use provided agent graph (OASIS pattern)
        if agent_graph is None:
            self.agent_graph = AgentGraph()
            # Add all agents to graph
            for agent in agents:
                self.agent_graph.add_agent(agent)
        else:
            self.agent_graph = agent_graph

        # Keep agents dict for backward compatibility
        self.agents: Dict[int, PinterestAgent] = {agent.agent_id: agent for agent in agents}
        self.pins: Dict[str, Pin] = {}  # pin_id -> Pin
        self.action_history: List[Action] = []
        self.step_count: int = 0

    def get_available_pins(self, limit: Optional[int] = None) -> List[Dict]:
        """Get list of available pins sorted by likes (most popular first)."""
        pins_list = [
            {
                "pin_id": pin.pin_id,
                "creator_id": pin.creator_id,
                "title": pin.title,
                "description": pin.description,
                "likes": pin.likes
            }
            for pin in self.pins.values()
        ]
        pins_list.sort(key=lambda x: x["likes"], reverse=True)
        if limit:
            pins_list = pins_list[:limit]
        return pins_list

    def get_pins_env(self, agent_id: int, limit: int = 10) -> List[Dict]:
        """
        Get recommended pins for an agent (OASIS pattern).
        Currently returns most popular pins, can be enhanced with interest-based filtering.

        Args:
            agent_id: ID of the agent requesting pins
            limit: Maximum number of pins to return

        Returns:
            List of pin dictionaries with pin_id, creator_id, title, description, likes
        """
        # Get all pins sorted by popularity
        all_pins = self.get_available_pins(limit=None)

        # Filter out agent's own pins
        other_pins = [p for p in all_pins if p['creator_id'] != agent_id]

        # Sort by likes (popularity)
        other_pins.sort(key=lambda x: x["likes"], reverse=True)

        return other_pins[:limit]

    def get_followers_env(self, agent_id: int) -> Dict:
        """
        Get follower information for an agent (OASIS pattern).

        Args:
            agent_id: ID of the agent

        Returns:
            Dict with follower count and list of follower IDs
        """
        followers = self.agent_graph.get_followers(agent_id)
        return {
            "count": len(followers),
            "list": followers
        }

    def get_following_env(self, agent_id: int) -> Dict:
        """
        Get following information for an agent (OASIS pattern).

        Args:
            agent_id: ID of the agent

        Returns:
            Dict with following count and list of followed agent IDs
        """
        following = self.agent_graph.get_following(agent_id)
        return {
            "count": len(following),
            "list": following
        }

    def to_text_prompt(self, agent_id: int) -> str:
        """
        Convert environment state to text prompt for LLM observation (OASIS pattern).
        This is what an agent "sees" when deciding on actions.

        Args:
            agent_id: ID of the agent observing the environment

        Returns:
            Text description of the environment suitable for LLM input
        """
        agent = self.agents.get(agent_id)
        if not agent:
            return "Agent not found in environment."

        # Get environment information
        pins = self.get_pins_env(agent_id, limit=5)
        followers = self.get_followers_env(agent_id)
        following = self.get_following_env(agent_id)

        # Build text prompt
        prompt = f"# ENVIRONMENT OBSERVATION\n\n"
        prompt += f"You are {agent.user_info.name} on Pinterest.\n\n"

        # Follower information
        prompt += f"## YOUR STATS\n"
        prompt += f"- Followers: {followers['count']}\n"
        prompt += f"- Following: {following['count']}\n"
        prompt += f"- Pins Created: {len(agent.created_pins)}\n"
        prompt += f"- Pins Liked: {len(agent.liked_pins)}\n\n"

        # Available pins
        prompt += f"## RECOMMENDED PINS\n"
        if pins:
            for i, pin in enumerate(pins, 1):
                pin_obj = self.pins.get(pin['pin_id'])
                likes_count = pin.get('likes', 0)
                comments_count = len(pin_obj.comments) if pin_obj else 0

                prompt += f"{i}. **{pin['title']}** (by Agent {pin['creator_id']})\n"
                prompt += f"   Pin ID: {pin['pin_id']}\n"
                prompt += f"   Description: {pin['description']}\n"
                prompt += f"   Engagement: {likes_count} ❤️ {comments_count} 💬\n\n"
        else:
            prompt += "No pins available yet.\n\n"

        # Follower/Following list
        if following['list']:
            prompt += f"## FOLLOWING ({following['count']} users)\n"
            for follower_id in following['list'][:5]:  # Show first 5
                follower = self.agents.get(follower_id)
                if follower:
                    prompt += f"- {follower.user_info.name} (Agent {follower_id})\n"
            if len(following['list']) > 5:
                prompt += f"- and {len(following['list']) - 5} more...\n"
            prompt += "\n"

        if followers['list']:
            prompt += f"## FOLLOWERS ({followers['count']} users)\n"
            for follower_id in followers['list'][:5]:  # Show first 5
                follower = self.agents.get(follower_id)
                if follower:
                    prompt += f"- {follower.user_info.name} (Agent {follower_id})\n"
            if len(followers['list']) > 5:
                prompt += f"- and {len(followers['list']) - 5} more...\n"
            prompt += "\n"

        return prompt
    
    def execute_action(self, action: Action) -> Dict:
        """
        Execute an action using PinterestAction (OASIS-inspired pattern).
        
        Args:
            action: Action to execute
        
        Returns:
            Dict with success status and message
        """
        pinterest_action = PinterestAction(action.agent_id, self)
        
        result = pinterest_action.execute(
            action_type=action.action_type,
            pin_id=action.pin_id,
            target_agent_id=action.target_agent_id,
            title=action.title,
            description=action.description,
            comment=action.comment
        )
        
        self.action_history.append(action)
        
        return result
    
    def step(self) -> List[Dict]:
        """Run one simulation step where each agent observes, decides, and takes an action (OASIS pattern)."""
        self.step_count += 1
        results = []

        # Get available pins for context
        available_pins = self.get_available_pins(limit=10)
        other_agents = [agent for agent in self.agents.values()]

        # Each agent observes environment, decides on action, and acts
        import time
        for i, agent in enumerate(self.agents.values()):
            # Add delay between agent calls to avoid rate limits (10 req/min = 6s between calls)
            if i > 0:
                time.sleep(6)  # Wait 6 seconds between agent calls

            # 1. Observe environment
            environment_observation = agent.observe_environment(self)

            # 2. Decide action based on observation
            decision = agent.decide_action(environment_observation, available_pins, other_agents)

            # 3. Act - Execute the decided action
            action_type_str = decision.get("action", "DO_NOTHING")
            try:
                action_type = ActionType[action_type_str]
            except KeyError:
                action_type = ActionType.DO_NOTHING

            # Validate pin_id if provided - must match an actual pin AND not be own pin
            pin_id = decision.get("pin_id")
            if pin_id and action_type in [ActionType.LIKE_PIN, ActionType.COMMENT]:
                # Check if pin_id exists in available pins
                valid_pin_ids = [p['pin_id'] for p in available_pins]
                if pin_id not in valid_pin_ids:
                    # Try to find a similar pin_id (in case of partial match)
                    matching_pins = [p for p in available_pins if pin_id in p['pin_id'] or p['pin_id'].startswith(pin_id[:8])]
                    if matching_pins:
                        pin_id = matching_pins[0]['pin_id']
                    else:
                        # Invalid pin_id, default to DO_NOTHING
                        action_type = ActionType.DO_NOTHING
                        pin_id = None
                else:
                    # Check if trying to interact with own pin
                    pin_info = next((p for p in available_pins if p['pin_id'] == pin_id), None)
                    if pin_info and pin_info['creator_id'] == agent.agent_id:
                        # Can't interact with own pin
                        action_type = ActionType.DO_NOTHING
                        pin_id = None

            action = Action(
                action_type=action_type,
                agent_id=agent.agent_id,
                pin_id=pin_id,
                target_agent_id=decision.get("agent_id"),  # For FOLLOW action
                title=decision.get("title"),
                description=decision.get("description"),
                comment=decision.get("comment")
            )

            # Execute the action through the action handler
            result = self.execute_action(action)
            results.append(result)
        
        return results
    
    def get_state_summary(self) -> Dict:
        """Get a summary of the current simulation state."""
        return {
            "step": self.step_count,
            "total_pins": len(self.pins),
            "total_actions": len(self.action_history),
            "pins": [
                {
                    "pin_id": pin.pin_id,
                    "creator": pin.creator_id,
                    "title": pin.title,
                    "likes": pin.likes,
                    "comments": len(pin.comments)
                }
                for pin in self.pins.values()
            ],
            "agents": [
                {
                    "agent_id": agent.agent_id,
                    "name": agent.user_info.name,
                    "following": len(agent.following),
                    "followers": len(agent.followers),
                    "pins_created": len(agent.created_pins),
                    "pins_liked": len(agent.liked_pins)
                }
                for agent in self.agents.values()
            ]
        }

