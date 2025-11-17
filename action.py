"""
PinterestAction - Handles all Pinterest action execution (OASIS-inspired).
"""
from typing import Dict, Optional
from datetime import datetime
import uuid

from action_types import ActionType


class PinterestAction:
    """
    Handles execution of Pinterest actions (OASIS-inspired pattern).
    Each action type has its own method for clean separation of concerns.
    """
    
    def __init__(self, agent_id: int, environment):
        """
        Initialize PinterestAction.
        
        Args:
            agent_id: ID of the agent performing actions
            environment: PinterestEnvironment instance
        """
        self.agent_id = agent_id
        self.env = environment
    
    def create_pin(self, title: Optional[str] = None, description: Optional[str] = None) -> Dict:
        """
        Create a new pin.
        
        Args:
            title: Optional pin title (will be generated if not provided)
            description: Optional pin description (will be generated if not provided)
        
        Returns:
            Dict with success status and message
        """
        agent = self.env.agents[self.agent_id]
        pin_content = agent.create_pin(title or "", description or "")
        
        pin_id = str(uuid.uuid4())

        from environment import Pin
        pin = Pin(
            pin_id=pin_id,
            creator_id=self.agent_id,
            title=pin_content["title"],
            description=pin_content["description"]
        )
        self.env.pins[pin_id] = pin
        agent.created_pins.append(pin_id)
        
        return {
            "success": True,
            "message": f"Agent {self.agent_id} created pin '{pin.title}'",
            "pin_id": pin_id
        }
    
    def like_pin(self, pin_id: str) -> Dict:
        """
        Like a pin.
        
        Args:
            pin_id: ID of the pin to like
        
        Returns:
            Dict with success status and message
        """
        if pin_id not in self.env.pins:
            return {"success": False, "message": "Invalid pin_id"}
        
        pin = self.env.pins[pin_id]
        agent = self.env.agents[self.agent_id]
        
        if pin.creator_id == self.agent_id:
            return {"success": False, "message": "Cannot like your own pin"}
        
        if pin_id not in agent.liked_pins:
            pin.likes += 1
            agent.liked_pins.append(pin_id)
            return {
                "success": True,
                "message": f"Agent {self.agent_id} liked pin '{pin.title}'"
            }
        else:
            return {"success": False, "message": "Already liked this pin"}
    
    def comment(self, pin_id: str, comment_text: Optional[str] = None) -> Dict:
        """
        Comment on a pin.
        
        Args:
            pin_id: ID of the pin to comment on
            comment_text: Optional comment text (will be generated if not provided)
        
        Returns:
            Dict with success status and message
        """
        if pin_id not in self.env.pins:
            return {"success": False, "message": "Invalid pin_id"}
        
        pin = self.env.pins[pin_id]
        agent = self.env.agents[self.agent_id]
        
        if pin.creator_id == self.agent_id:
            return {"success": False, "message": "Cannot comment on your own pin"}
        
        if not comment_text:
            comment_text = agent.generate_comment({
                "title": pin.title,
                "description": pin.description
            })
        
        comment = {
            "agent_id": self.agent_id,
            "comment": comment_text,
            "timestamp": datetime.now().isoformat()
        }
        pin.comments.append(comment)
        
        if pin_id not in agent.comments:
            agent.comments[pin_id] = []
        agent.comments[pin_id].append(comment_text)
        
        return {
            "success": True,
            "message": f"Agent {self.agent_id} commented on pin '{pin.title}': '{comment_text}'"
        }
    
    def follow(self, target_agent_id: int) -> Dict:
        """
        Follow another agent.
        
        Args:
            target_agent_id: ID of the agent to follow
        
        Returns:
            Dict with success status and message
        """
        if target_agent_id not in self.env.agents:
            return {"success": False, "message": "Invalid target_agent_id"}
        
        # Use agent graph to manage relationships (OASIS pattern)
        if not self.env.agent_graph.has_edge(self.agent_id, target_agent_id):
            self.env.agent_graph.add_edge(self.agent_id, target_agent_id, "follows")
            return {
                "success": True,
                "message": f"Agent {self.agent_id} started following Agent {target_agent_id}"
            }
        else:
            return {"success": False, "message": "Already following this agent"}
    
    def do_nothing(self) -> Dict:
        """
        Agent chooses to do nothing (browsing).
        
        Returns:
            Dict with success status and message
        """
        return {
            "success": True,
            "message": f"Agent {self.agent_id} is browsing..."
        }
    
    def execute(self, action_type: ActionType, **kwargs) -> Dict:
        """
        Execute an action based on action type.
        This is a convenience method that routes to the appropriate action method.
        
        Args:
            action_type: Type of action to execute
            **kwargs: Additional arguments for the action
        
        Returns:
            Dict with success status and message
        """
        if action_type == ActionType.CREATE_PIN:
            return self.create_pin(
                title=kwargs.get("title"),
                description=kwargs.get("description")
            )
        elif action_type == ActionType.LIKE_PIN:
            return self.like_pin(kwargs.get("pin_id"))
        elif action_type == ActionType.COMMENT:
            return self.comment(
                pin_id=kwargs.get("pin_id"),
                comment_text=kwargs.get("comment")
            )
        elif action_type == ActionType.FOLLOW:
            return self.follow(kwargs.get("target_agent_id"))
        elif action_type == ActionType.DO_NOTHING:
            return self.do_nothing()
        else:
            return {"success": False, "message": f"Unknown action type: {action_type}"}

