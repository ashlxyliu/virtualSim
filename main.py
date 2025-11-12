"""
Main script to run a simple 2-agent Pinterest simulation.
"""
import asyncio
from agent import PinterestAgent, AgentProfile
from environment import PinterestEnvironment
from actions import Action, ActionType


def create_sample_agents() -> list[PinterestAgent]:
    """Create two sample Pinterest agents with different interests."""
    
    # Agent 1: Food enthusiast
    profile1 = AgentProfile(
        name="Alex",
        interests=["cooking", "baking", "healthy recipes", "food photography"],
        personality="Creative and passionate about trying new recipes. Loves sharing cooking tips.",
        bio="Home cook passionate about creating delicious meals"
    )
    agent1 = PinterestAgent(agent_id=0, profile=profile1)
    
    # Agent 2: Travel enthusiast
    profile2 = AgentProfile(
        name="Sam",
        interests=["travel", "photography", "adventure", "destinations"],
        personality="Adventurous and loves exploring new places. Enjoys sharing travel experiences.",
        bio="Travel blogger and adventure seeker"
    )
    agent2 = PinterestAgent(agent_id=1, profile=profile2)
    
    return [agent1, agent2]


def print_interaction_log(results: list, env: PinterestEnvironment):
    """Print a formatted log of interactions."""
    print("\n" + "="*80)
    print(f"STEP {env.step_count} - INTERACTIONS")
    print("="*80)
    
    for result in results:
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ {result['message']}")
    
    # Show current pins
    if env.pins:
        print("\n📌 CURRENT PINS:")
        for pin in env.pins.values():
            print(f"  • [{pin.pin_id[:8]}...] '{pin.title}' by Agent {pin.creator_id}")
            print(f"    Description: {pin.description[:100]}...")
            print(f"    ❤️  {pin.likes} likes | 💬 {len(pin.comments)} comments")
            if pin.comments:
                print("    Comments:")
                for comment in pin.comments[-3:]:  # Show last 3 comments
                    print(f"      - Agent {comment['agent_id']}: \"{comment['comment']}\"")
            print()


def print_summary(env: PinterestEnvironment):
    """Print a summary of the simulation state."""
    state = env.get_state_summary()
    
    print("\n" + "="*80)
    print("SIMULATION SUMMARY")
    print("="*80)
    print(f"Total Steps: {state['step']}")
    print(f"Total Pins Created: {state['total_pins']}")
    print(f"Total Actions: {state['total_actions']}")
    
    print("\n👥 AGENTS:")
    for agent_info in state['agents']:
        print(f"  Agent {agent_info['agent_id']} ({agent_info['name']}):")
        print(f"    - Following: {agent_info['following']} users")
        print(f"    - Followers: {agent_info['followers']} users")
        print(f"    - Pins Created: {agent_info['pins_created']}")
        print(f"    - Pins Liked: {agent_info['pins_liked']}")
    
    print("\n📌 ALL PINS:")
    for pin_info in state['pins']:
        pin = env.pins[pin_info['pin_id']]
        print(f"  [{pin_info['pin_id'][:8]}...] '{pin_info['title']}'")
        print(f"    Creator: Agent {pin_info['creator']}")
        print(f"    ❤️  {pin_info['likes']} likes | 💬 {pin_info['comments']} comments")
        if pin.comments:
            for comment in pin.comments:
                print(f"      💬 Agent {comment['agent_id']}: \"{comment['comment']}\"")


def main():
    """Run the Pinterest simulation."""
    print("🏝️  Pinterest Virtual Simulation")
    print("="*80)
    print("Creating 2 agents...")
    
    # Create agents
    agents = create_sample_agents()
    print(f"✓ Created Agent 0: {agents[0].profile.name} - {', '.join(agents[0].profile.interests)}")
    print(f"✓ Created Agent 1: {agents[1].profile.name} - {', '.join(agents[1].profile.interests)}")
    
    # Create environment
    env = PinterestEnvironment(agents)
    print("\n✓ Environment initialized")
    
    # Run simulation for a few steps
    num_steps = 5
    print(f"\n🚀 Running simulation for {num_steps} steps...\n")
    
    for step in range(num_steps):
        results = env.step()
        print_interaction_log(results, env)
        
        # Small delay to make output readable
        import time
        time.sleep(0.5)
    
    # Print final summary
    print_summary(env)
    
    print("\n✅ Simulation complete!")


if __name__ == "__main__":
    main()

