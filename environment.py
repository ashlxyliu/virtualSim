"""
Pinterest Simulation Environment - Manages agents and their interactions.
"""
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from agent import PinterestAgent, AgentProfile
from actions import Action, ActionType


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
    """Environment that manages the Pinterest simulation."""
    
    def __init__(self, agents: List[PinterestAgent]):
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
    
    def execute_action(self, action: Action) -> Dict:
        """Execute an action and return result."""
        result = {"success": False, "message": ""}
        
        if action.action_type == ActionType.CREATE_PIN:
            agent = self.agents[action.agent_id]
            pin_content = agent.create_pin(action.title or "", action.description or "")
            
            pin_id = str(uuid.uuid4())
            pin = Pin(
                pin_id=pin_id,
                creator_id=action.agent_id,
                title=pin_content["title"],
                description=pin_content["description"]
            )
            self.pins[pin_id] = pin
            agent.created_pins.append(pin_id)
            
            result = {
                "success": True,
                "message": f"Agent {action.agent_id} created pin '{pin.title}'",
                "pin_id": pin_id
            }
        
        elif action.action_type == ActionType.LIKE_PIN:
            if action.pin_id and action.pin_id in self.pins:
                pin = self.pins[action.pin_id]
                agent = self.agents[action.agent_id]
                
                if action.pin_id not in agent.liked_pins:
                    pin.likes += 1
                    agent.liked_pins.append(action.pin_id)
                    result = {
                        "success": True,
                        "message": f"Agent {action.agent_id} liked pin '{pin.title}'"
                    }
                else:
                    result = {"success": False, "message": "Already liked this pin"}
            else:
                result = {"success": False, "message": "Invalid pin_id"}
        
        elif action.action_type == ActionType.COMMENT:
            if action.pin_id and action.pin_id in self.pins:
                pin = self.pins[action.pin_id]
                agent = self.agents[action.agent_id]
                
                comment_text = action.comment
                if not comment_text:
                    # Generate comment if not provided
                    comment_text = agent.generate_comment({
                        "title": pin.title,
                        "description": pin.description
                    })
                
                comment = {
                    "agent_id": action.agent_id,
                    "comment": comment_text,
                    "timestamp": datetime.now().isoformat()
                }
                pin.comments.append(comment)
                
                if action.pin_id not in agent.comments:
                    agent.comments[action.pin_id] = []
                agent.comments[action.pin_id].append(comment_text)
                
                result = {
                    "success": True,
                    "message": f"Agent {action.agent_id} commented on pin '{pin.title}': '{comment_text}'"
                }
            else:
                result = {"success": False, "message": "Invalid pin_id"}
        
        elif action.action_type == ActionType.FOLLOW:
            if action.target_agent_id and action.target_agent_id in self.agents:
                follower = self.agents[action.agent_id]
                followee = self.agents[action.target_agent_id]
                
                if action.target_agent_id not in follower.following:
                    follower.following.append(action.target_agent_id)
                    followee.followers.append(action.agent_id)
                    result = {
                        "success": True,
                        "message": f"Agent {action.agent_id} started following Agent {action.target_agent_id}"
                    }
                else:
                    result = {"success": False, "message": "Already following this agent"}
            else:
                result = {"success": False, "message": "Invalid target_agent_id"}
        
        elif action.action_type == ActionType.DO_NOTHING:
            result = {
                "success": True,
                "message": f"Agent {action.agent_id} is browsing..."
            }
        
        self.action_history.append(action)
        return result
    
    def step(self) -> List[Dict]:
        """Run one simulation step where each agent decides and takes an action."""
        self.step_count += 1
        results = []
        
        # Get available pins for context
        available_pins = self.get_available_pins(limit=10)
        other_agents = [agent for agent in self.agents.values()]
        
        # Each agent decides on an action
        for agent in self.agents.values():
            decision = agent.decide_action(available_pins, other_agents)
            
            # Convert decision to Action object
            action_type_str = decision.get("action", "DO_NOTHING")
            try:
                action_type = ActionType[action_type_str]
            except KeyError:
                action_type = ActionType.DO_NOTHING
            
            action = Action(
                action_type=action_type,
                agent_id=agent.agent_id,
                pin_id=decision.get("pin_id"),
                target_agent_id=decision.get("agent_id"),  # For FOLLOW action
                title=decision.get("title"),
                description=decision.get("description"),
                comment=decision.get("comment")
            )
            
            # Execute the action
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
                    "name": agent.profile.name,
                    "following": len(agent.following),
                    "followers": len(agent.followers),
                    "pins_created": len(agent.created_pins),
                    "pins_liked": len(agent.liked_pins)
                }
                for agent in self.agents.values()
            ]
        }

