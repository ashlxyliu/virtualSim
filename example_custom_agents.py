"""
Example: Create custom agents with different interests and run a simulation.
"""
from agent import PinterestAgent, AgentProfile
from environment import PinterestEnvironment
from actions import Action, ActionType


def create_custom_agents():
    """Create custom agents with specific interests."""
    
    # Fashion enthusiast
    fashion_profile = AgentProfile(
        name="Fashionista",
        interests=["fashion", "style", "outfits", "trends", "accessories"],
        personality="Trendy and style-conscious. Loves sharing outfit ideas and fashion tips.",
        bio="Fashion blogger and style enthusiast"
    )
    agent1 = PinterestAgent(agent_id=0, profile=fashion_profile)
    
    # Fitness enthusiast
    fitness_profile = AgentProfile(
        name="FitLife",
        interests=["fitness", "workouts", "health", "nutrition", "wellness"],
        personality="Health-focused and motivational. Enjoys sharing workout routines and healthy recipes.",
        bio="Fitness coach and wellness advocate"
    )
    agent2 = PinterestAgent(agent_id=1, profile=fitness_profile)
    
    return [agent1, agent2]


def run_simulation():
    """Run a simulation with custom agents."""
    print("🏝️  Custom Pinterest Simulation")
    print("="*80)
    
    agents = create_custom_agents()
    env = PinterestEnvironment(agents)
    
    print(f"✓ Created Agent 0: {agents[0].profile.name}")
    print(f"✓ Created Agent 1: {agents[1].profile.name}")
    print("\n🚀 Running simulation...\n")
    
    # Run for 3 steps
    for step in range(3):
        print(f"\n{'='*80}")
        print(f"STEP {step + 1}")
        print('='*80)
        
        results = env.step()
        for result in results:
            print(f"  {result['message']}")
        
        # Show pins after each step
        if env.pins:
            print("\n📌 Current Pins:")
            for pin in env.pins.values():
                print(f"  • '{pin.title}' by Agent {pin.creator_id}")
                print(f"    {pin.description[:80]}...")
                print(f"    ❤️  {pin.likes} likes | 💬 {len(pin.comments)} comments")
    
    print("\n✅ Simulation complete!")


if __name__ == "__main__":
    run_simulation()

