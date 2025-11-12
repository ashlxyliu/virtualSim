# Pinterest Virtual Simulation

A simplified multi-agent simulation system inspired by OASIS (Open Agent Social Interaction Simulations), designed to simulate Pinterest user interactions with AI agents.

## Overview

This project simulates Pinterest user interactions using AI agents. Each agent has unique interests, personality traits, and can perform actions like creating pins, liking content, commenting, and following other users.

## Features

- **2-Agent Simulation**: Start with 2 Pinterest agents with different interests
- **Pinterest Actions**: Create pins, like pins, comment, and follow users
- **AI-Powered Decisions**: Agents use GPT-4o-mini to make decisions based on their interests
- **Interaction Logging**: See all agent interactions in real-time

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up OpenAI API Key

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

Or export it as an environment variable:

```bash
export OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run the Simulation

```bash
python main.py
```

## Project Structure

```
virtualsim/
├── agent.py          # PinterestAgent class and AgentProfile
├── actions.py        # Action types and Action class
├── environment.py    # PinterestEnvironment simulation manager
├── main.py          # Main script to run simulation
├── requirements.txt  # Python dependencies
└── README.md        # This file
```

## How It Works

1. **Agents**: Each agent has a profile with:
   - Name
   - Interests (e.g., "cooking", "travel")
   - Personality traits
   - Bio

2. **Actions**: Agents can:
   - `CREATE_PIN`: Create a new pin with title and description
   - `LIKE_PIN`: Like an existing pin
   - `COMMENT`: Comment on a pin
   - `FOLLOW`: Follow another agent
   - `DO_NOTHING`: Browse without taking action

3. **Decision Making**: Agents use GPT-4o-mini to:
   - Decide which action to take based on available content
   - Generate pin titles and descriptions
   - Write comments on pins

4. **Environment**: The environment manages:
   - All pins created by agents
   - Likes and comments
   - Following relationships
   - Action history

## Example Output

The simulation will show:
- Each step's interactions
- Pins created with titles and descriptions
- Likes and comments on pins
- Following relationships
- A final summary of all interactions

## Customization

### Create Custom Agents

Edit `main.py` to create agents with different profiles:

```python
profile = AgentProfile(
    name="YourName",
    interests=["interest1", "interest2"],
    personality="Personality description",
    bio="Short bio"
)
agent = PinterestAgent(agent_id=0, profile=profile)
```

### Adjust Simulation Steps

Change the `num_steps` variable in `main.py` to run more or fewer simulation steps.

## Future Enhancements

- Load Pinterest data from external datasets
- Support for more agents
- Visualization of interactions
- Pin categories and boards
- Recommendation algorithms
- More complex interaction patterns

## References

- [OASIS by Camel AI](https://github.com/camel-ai/oasis)
- [OASIS Paper](https://openreview.net/pdf?id=gS0hprhg72)

## License

This is a simplified educational project inspired by OASIS.

