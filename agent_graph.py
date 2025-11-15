"""
AgentGraph class - Manages social relationship graph.
Simplified dict-based implementation for 100 agents.
"""
from typing import Dict, List, Optional, Tuple
from agent import PinterestAgent


class AgentGraph:
    """
    Manages social relationship graph between agents.
    """
    
    def __init__(self):
        """Initialize empty agent graph."""
        self.agents: Dict[int, PinterestAgent] = {}  # agent_id -> agent
        self.edges: Dict[Tuple[int, int], str] = {}  # (from_id, to_id) -> relationship_type
        self.agent_mappings: Dict[int, int] = {}  # agent_id -> user_id (for future database integration)
    
    def add_agent(self, agent: PinterestAgent) -> None:
        """
        Add an agent to the graph.
        
        Args:
            agent: PinterestAgent to add
        """
        self.agents[agent.agent_id] = agent
    
    def get_agent(self, agent_id: int) -> Optional[PinterestAgent]:
        """
        Get agent by ID.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            PinterestAgent or None if not found
        """
        return self.agents.get(agent_id)
    
    def get_agents(self, agent_ids: Optional[List[int]] = None) -> Dict[int, PinterestAgent]:
        """
        Get agents by IDs, or all agents if None.
        
        Args:
            agent_ids: List of agent IDs, or None for all
        
        Returns:
            Dictionary of agent_id -> agent
        """
        if agent_ids is None:
            return self.agents.copy()
        return {aid: self.agents[aid] for aid in agent_ids if aid in self.agents}
    
    def add_edge(self, from_id: int, to_id: int, relationship: str = "follows") -> None:
        """
        Add a relationship edge between agents.
        
        Args:
            from_id: Source agent ID
            to_id: Target agent ID
            relationship: Type of relationship (default: "follows")
        """
        if from_id not in self.agents or to_id not in self.agents:
            raise ValueError(f"Both agents must exist in graph: {from_id}, {to_id}")
        
        self.edges[(from_id, to_id)] = relationship
        
        # Update agent's internal state
        if relationship == "follows":
            if to_id not in self.agents[from_id].following:
                self.agents[from_id].following.append(to_id)
            if from_id not in self.agents[to_id].followers:
                self.agents[to_id].followers.append(from_id)
    
    def remove_edge(self, from_id: int, to_id: int) -> None:
        """
        Remove a relationship edge.
        
        Args:
            from_id: Source agent ID
            to_id: Target agent ID
        """
        if (from_id, to_id) in self.edges:
            del self.edges[(from_id, to_id)]
            
            # Update agent's internal state
            if to_id in self.agents[from_id].following:
                self.agents[from_id].following.remove(to_id)
            if from_id in self.agents[to_id].followers:
                self.agents[to_id].followers.remove(from_id)
    
    def get_followers(self, agent_id: int) -> List[int]:
        """
        Get all followers of an agent.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            List of follower agent IDs
        """
        return [
            from_id for (from_id, to_id), rel in self.edges.items()
            if to_id == agent_id and rel == "follows"
        ]
    
    def get_following(self, agent_id: int) -> List[int]:
        """
        Get all agents that this agent follows.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            List of followed agent IDs
        """
        return [
            to_id for (from_id, to_id), rel in self.edges.items()
            if from_id == agent_id and rel == "follows"
        ]
    
    def has_edge(self, from_id: int, to_id: int) -> bool:
        """
        Check if an edge exists between two agents.
        
        Args:
            from_id: Source agent ID
            to_id: Target agent ID
        
        Returns:
            True if edge exists
        """
        return (from_id, to_id) in self.edges
    
    def get_edge_count(self) -> int:
        """Get total number of edges in graph."""
        return len(self.edges)
    
    def get_agent_count(self) -> int:
        """Get total number of agents in graph."""
        return len(self.agents)

