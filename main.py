"""
Main script to run Pinterest simulation with multiple agents.
"""
from agent import PinterestAgent
from environment import PinterestEnvironment
from action_types import Action, ActionType
from user_info import UserInfo


def create_sample_agents() -> list[PinterestAgent]:
    """Create 3-4 sample Pinterest agents with overlapping interests."""
    
    # Agent 1: Food & Cooking enthusiast
    user_info1 = UserInfo.from_agent_profile(
        name="Alex",
        description="Home cook passionate about creating delicious meals",
        interests=["cooking", "baking", "healthy recipes", "food photography"],
        personality="Creative and passionate about trying new recipes. Loves sharing cooking tips."
    )
    agent1 = PinterestAgent(agent_id=0, user_info=user_info1)
    
    # Agent 2: Travel & Photography enthusiast
    user_info2 = UserInfo.from_agent_profile(
        name="Sam",
        description="Travel blogger and adventure seeker",
        interests=["travel", "photography", "adventure", "destinations"],
        personality="Adventurous and loves exploring new places. Enjoys sharing travel experiences."
    )
    agent2 = PinterestAgent(agent_id=1, user_info=user_info2)
    
    # Agent 3: Fashion & Aesthetic enthusiast
    user_info3 = UserInfo.from_agent_profile(
        name="Jordan",
        description="Fashion blogger and style enthusiast",
        interests=["fashion", "aesthetic", "style", "beauty"],
        personality="Trendy and style-conscious. Loves sharing outfit ideas and fashion tips."
    )
    agent3 = PinterestAgent(agent_id=2, user_info=user_info3)
    
    # Agent 4: Cooking & Crafts enthusiast
    user_info4 = UserInfo.from_agent_profile(
        name="Casey",
        description="Home cook and craft enthusiast",
        interests=["cooking", "crafts", "diy", "home decor"],
        personality="Creative DIY enthusiast who loves cooking and home projects."
    )
    agent4 = PinterestAgent(agent_id=3, user_info=user_info4)
    
    return [agent1, agent2, agent3, agent4]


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
    import os
    
    print("🏝️  Pinterest Virtual Simulation")
    print("="*80)
    
    # Check if CSV file exists
    csv_path = "./data/pinterest_users.csv"
    if os.path.exists(csv_path):
        print(f"📂 Found CSV file: {csv_path}")
        print("Creating agents from CSV data...")
        from csv_loader import create_agents_from_csv
        agents = create_agents_from_csv(csv_path, num_agents=4)
        
        if not agents:
            print("⚠️  Could not load agents from CSV, using sample agents instead")
            agents = create_sample_agents()
    else:
        print("📝 No CSV file found, creating sample agents...")
        print(f"   (To use CSV data, place your file at: {csv_path})")
        agents = create_sample_agents()
    
    print(f"\n✓ Created {len(agents)} agents")
    
    # Create environment
    env = PinterestEnvironment(agents)
    print("\n✓ Environment initialized")
    
    # Run simulation for a few steps
    num_steps = 5
    print(f"\n🚀 Running simulation for {num_steps} steps...\n")
    print("💡 Note: Adding delays between API calls to respect free tier limits (10 req/min)\n")
    
    import time
    for step in range(num_steps):
        results = env.step()
        print_interaction_log(results, env)
        
        if step < num_steps - 1:
            time.sleep(2)
    
    # Print final summary
    print_summary(env)
    
    print("\n✅ Simulation complete!")


if __name__ == "__main__":
    main()

