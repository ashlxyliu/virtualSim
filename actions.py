"""
Action types for Pinterest simulation.
"""
from enum import Enum
from typing import Dict, Optional
from dataclasses import dataclass


class ActionType(Enum):
    """Types of actions agents can take."""
    CREATE_PIN = "CREATE_PIN"
    LIKE_PIN = "LIKE_PIN"
    COMMENT = "COMMENT"
    FOLLOW = "FOLLOW"
    DO_NOTHING = "DO_NOTHING"


@dataclass
class Action:
    """Represents an action taken by an agent."""
    action_type: ActionType
    agent_id: int
    pin_id: Optional[str] = None
    target_agent_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    comment: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert action to dictionary for logging."""
        return {
            "action_type": self.action_type.value,
            "agent_id": self.agent_id,
            "pin_id": self.pin_id,
            "target_agent_id": self.target_agent_id,
            "title": self.title,
            "description": self.description,
            "comment": self.comment
        }

