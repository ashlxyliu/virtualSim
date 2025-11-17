"""
Agent Generator - Unified agent creation function.
Creates agents from CSV, sets up environment, and returns AgentGraph.
Uses Ollama for local LLM inference.
"""
from typing import List, Optional, Dict
from agent import PinterestAgent, OllamaClient
from environment import PinterestEnvironment
from agent_graph import AgentGraph
from user_info import UserInfo
from csv_loader import load_pinterest_csv, create_agent_from_csv_row


async def generate_pinterest_agents(
    csv_path: str,
    agent_graph: Optional[AgentGraph] = None,
    num_agents: Optional[int] = None,
    verbose: bool = True,
) -> tuple[AgentGraph, PinterestEnvironment]:
    """
    Generate Pinterest agents from CSV file (OASIS pattern).

    Args:
        csv_path: Path to CSV file with agent data
        agent_graph: Existing AgentGraph or None to create new
        num_agents: Limit number of agents to create (None = all)
        verbose: Print creation progress (default: True)

    Returns:
        tuple: (AgentGraph with all agents, PinterestEnvironment)

    Example:
        agent_graph, env = await generate_pinterest_agents(
            csv_path="./data/pinterest_users.csv",
            num_agents=10
        )
    """
    users = load_pinterest_csv(csv_path)

    if not users:
        if verbose:
            print("❌ No users loaded from CSV")
        return None, None

    # Limit number of agents if specified
    if num_agents:
        users = users[:num_agents]

    if verbose:
        print(f"📝 Creating {len(users)} agents from CSV...\n")

    # Create or use existing graph
    if agent_graph is None:
        agent_graph = AgentGraph()
        if verbose:
            print("✓ Created new AgentGraph")
    else:
        if verbose:
            print("✓ Using existing AgentGraph")

    # Create shared Ollama client for all agents
    try:
        ollama_client = OllamaClient()
        if verbose:
            print("✓ Connected to Ollama (localhost:11434)\n")
    except Exception as e:
        if verbose:
            print(f"⚠️  Could not connect to Ollama: {e}")
            print("   Make sure Ollama is running: ollama serve\n")
        ollama_client = None

    # Create agents
    agents = []
    for i, user_data in enumerate(users):
        agent = create_agent_from_csv_row(user_data, agent_id=i, ollama_client=ollama_client)

        # Add to graph
        agent_graph.add_agent(agent)
        agents.append(agent)

        if verbose:
            interests = agent.user_info.profile.get("other_info", {}).get("interests", [])
            interests_str = ", ".join(interests[:3]) if interests else "general"
            print(f"  ✓ Agent {i}: {agent.user_info.name:20} → {interests_str}")

    # Create environment with all agents
    if verbose:
        print(f"\n✓ Initializing environment with {len(agents)} agents")

    env = PinterestEnvironment(agents, agent_graph=agent_graph)

    if verbose:
        print(f"✓ Environment ready\n")

    return agent_graph, env


def generate_pinterest_agents_sync(
    csv_path: str,
    agent_graph: Optional[AgentGraph] = None,
    num_agents: Optional[int] = None,
    verbose: bool = True,
) -> tuple[AgentGraph, PinterestEnvironment]:
    """
    Synchronous version of generate_pinterest_agents (without async).
    Use this if you don't need async functionality.

    Args:
        csv_path: Path to CSV file with agent data
        agent_graph: Existing AgentGraph or None to create new
        num_agents: Limit number of agents to create (None = all)
        verbose: Print creation progress (default: True)

    Returns:
        tuple: (AgentGraph with all agents, PinterestEnvironment)

    Example:
        agent_graph, env = generate_pinterest_agents_sync(
            csv_path="./data/pinterest_users.csv",
            num_agents=10
        )
    """

    # Load user data from CSV
    users = load_pinterest_csv(csv_path)

    if not users:
        if verbose:
            print("❌ No users loaded from CSV")
        return None, None

    # Limit number of agents if specified
    if num_agents:
        users = users[:num_agents]

    if verbose:
        print(f"📝 Creating {len(users)} agents from CSV...\n")

    # Create or use existing graph
    if agent_graph is None:
        agent_graph = AgentGraph()
        if verbose:
            print("✓ Created new AgentGraph")
    else:
        if verbose:
            print("✓ Using existing AgentGraph")

    # Create shared Ollama client for all agents
    try:
        ollama_client = OllamaClient()
        if verbose:
            print("✓ Connected to Ollama (localhost:11434)\n")
    except Exception as e:
        if verbose:
            print(f"⚠️  Could not connect to Ollama: {e}")
            print("   Make sure Ollama is running: ollama serve\n")
        ollama_client = None

    # Create agents
    agents = []
    for i, user_data in enumerate(users):
        agent = create_agent_from_csv_row(user_data, agent_id=i, ollama_client=ollama_client)

        # Add to graph
        agent_graph.add_agent(agent)
        agents.append(agent)

        if verbose:
            interests = agent.user_info.profile.get("other_info", {}).get("interests", [])
            interests_str = ", ".join(interests[:3]) if interests else "general"
            print(f"  ✓ Agent {i}: {agent.user_info.name:20} → {interests_str}")

    if verbose:
        print(f"\n✓ Initializing environment with {len(agents)} agents")

    env = PinterestEnvironment(agents, agent_graph=agent_graph)

    if verbose:
        print(f"✓ Environment ready\n")

    return agent_graph, env
