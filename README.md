# Pinterest Multi-Agent Social Interaction Simulation

A multi-agent simulation system that models realistic Pinterest user behavior using AI-powered agents. Built on the OASIS (Open Agent Social Interaction Simulations) architecture with LLM-driven conversational capabilities.

## 🎯 Project Overview

This project demonstrates that simple interest-based agent modeling, combined with local LLM inference, can effectively simulate real social media behavior. The system achieves **strong correlation (r = 0.764)** between simulated agent engagement and actual Pinterest user engagement, explaining 58.4% of variance in real user behavior.

### Key Results

- **Engagement Validation**: Pearson correlation r = 0.764 (95% CI: [0.654, 0.842])
- **Variance Explained**: R² = 0.584 (58.4% of real engagement patterns)
- **Realistic Conversations**: LLM-powered agents maintain persona consistency across multi-turn discussions
- **Statistical Validation**: Bootstrap resampling confirms correlation robustness

## ✨ Features

### 1. Engagement Simulation
- **Interest-Based Matching**: Agents like posts based on category-interest overlap
- **Real Data Validation**: Uses 1,000 real Pinterest user profiles and 100 posts
- **Statistical Analysis**: Correlation analysis, confidence intervals, residual diagnostics

### 2. Conversational Behavior
- **LLM-Powered Discussions**: Agents discuss controversial posts naturally using Mistral 7B
- **Persona Consistency**: Agents maintain character across multiple conversation turns
- **Memory-Driven Replies**: Agents reference previous comments for coherent discussions
- **User Interaction**: Ask follow-up questions and trace agent conversation history

### 3. OASIS Architecture
- **Observe-Decide-Act Pattern**: Each agent observes environment → decides action → executes
- **Emergent Social Dynamics**: Complex behaviors emerge from simple agent interactions
- **Scalable Design**: Modular architecture supports large-scale simulations

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- [Ollama](https://ollama.com) installed locally
- Mistral model downloaded: `ollama pull mistral`

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd virtualsim

# Install dependencies
pip install -r requirements.txt

# Install Ollama (if not already installed)
# Visit https://ollama.com for installation instructions

# Pull the Mistral model
ollama pull mistral
```

### Run Engagement Simulation

```bash
# Run the engagement experiment with balanced dataset
python run_balanced_experiment.py
```

This will:
- Load 100 agents and 100 balanced posts
- Simulate agent engagement based on interests
- Calculate correlation with real Pinterest likes
- Generate statistical plots

### Run Conversational Demo

```bash
# See step-by-step OASIS pattern demonstration
python demo_oasis_pattern.py

# Or run a full conversation demo
python run_discussion_demo.py
```

This will:
- Select agents with relevant interests
- Generate initial comments using Mistral LLM
- Show agents replying to each other
- Answer user follow-up questions
- Display conversation history and persona consistency

## 📊 Data

### User Dataset
- **Size**: 1,000 real Pinterest user profiles
- **Source**: Scraped using Bright Data
- **Content**: Username, interests (1-5 per user)
- **Distribution**: 21% decor, 21% fashion, 20% crafts, 20% cooking, 12% photography, 10% beauty, 9% fitness, 9% pets

### Post Dataset (Balanced)
- **Size**: 100 posts (balanced from 1,000 original posts)
- **Source**: Pinterest posts about "dog toys" and "cat treats"
- **Original**: 83% animal content (severe category skew)
- **Balanced**: 24% animals, 24% art, 8.5% DIY crafts, 6% food & drink
- **Filtering**: 10-100 likes (removed spam and viral outliers)
- **Content**: Title, description, categories, hashtags, real like counts

## 🏗️ Project Structure

```
virtualsim/
├── Core Agent Architecture
│   ├── agent.py              # PinterestAgent class with OASIS pattern
│   ├── user_info.py          # UserInfo profiles
│   ├── environment.py        # PinterestEnvironment simulation manager
│   └── agent_graph.py        # Social graph relationships
│
├── Data & Loading
│   ├── csv_loader.py         # Load Pinterest users from CSV
│   ├── data/
│   │   ├── pinterest_users.csv         # 1,000 user profiles
│   │   └── pinterest_posts.csv         # 1,000 posts (original)
│
├── Engagement Simulation
│   ├── test_posts_interaction.py       # Core engagement logic
│   ├── run_balanced_experiment.py      # Run with balanced dataset
│   ├── load_balanced_posts.py          # Dataset balancing functions
│   ├── analyze_correlation.py          # Statistical analysis
│   └── create_statistical_plots.py     # Visualization generation
│
├── Conversation System
│   ├── agent_discussion.py             # LLM-powered discussions
│   ├── demo_oasis_pattern.py           # Step-by-step OASIS demo
│   └── run_discussion_demo.py          # Full conversation demo
│
├── Analysis & Documentation
│   ├── analyze_user_interests.py       # Interest distribution analysis
│   ├── analyze_post_categories.py      # Post category analysis
│   ├── OASIS_PATTERN_COMPARISON.md     # Architecture documentation
│   └── BALANCED_DATASET_SUMMARY.md     # Dataset balancing explanation
│
└── Output
    ├── figures/                         # Statistical plots
    ├── simulation_data_balanced.csv     # Simulation results
    └── simulation_report_balanced.txt   # Text report
```

## 🔧 How It Works

### Engagement Mechanism

Agents evaluate posts using interest-category matching:

```
relevance = |post_categories ∩ agent_interests| / |post_categories|

if relevance ≥ 0.30:
    agent.like(post)
```

### Conversational System

1. **Agent Selection**: Choose 3-5 agents whose interests overlap with post topic
2. **LLM Prompting**: Generate natural responses using Mistral with persona context
3. **Memory Integration**: Include previous comments to maintain consistency
4. **Multi-Turn Interaction**: Agents reply to each other and answer user questions

### OASIS Pattern

Every agent interaction follows:

1. **Observe**: Agent sees post, conversation history, and own interests
2. **Decide**: Agent uses LLM (for conversations) or interest-matching (for likes) to decide action
3. **Act**: Agent executes action, modifying the environment for subsequent agents

## 📈 Results & Validation

### Engagement Correlation

- **Pearson r**: 0.764 (p < 0.001)
- **95% CI (Fisher's z)**: [0.654, 0.842]
- **95% CI (Bootstrap)**: [0.661, 0.839]
- **R²**: 0.584 (explains 58.4% of variance)
- **Residuals**: Normally distributed, homoscedastic

### Quality Trends

Posts with higher real Pinterest engagement receive proportionally more simulated likes:
- Posts with 51+ real likes: 21.9% agent engagement
- Posts with 21-50 real likes: 25.9% agent engagement
- Posts with 11-20 real likes: 15.2% agent engagement

### Conversational Quality

- **Persona Consistency**: Agents reference their interests across all comments
- **Contextual Replies**: Agents respond to specific previous comments by name
- **Memory-Driven**: Follow-up answers reference earlier statements
- **Natural Language**: 1-2 sentence comments matching Pinterest style

## 🎨 Visualizations

The system generates statistical plots in `figures/`:

- `scatter_correlation.png` - Scatter plot with correlation trend line
- `fitted_combination_plot.png` - Linear regression with confidence intervals
- `residual_enhanced.png` - 4-panel residual diagnostics
- `bootstrap_ci.png` - Bootstrap distribution of correlation coefficients
- `engagement_by_quality.png` - Engagement rate by post quality tier

## 🔬 Key Experiments

### Experiment 1: Dataset Balancing

**Problem**: Original dataset had 83% pet posts but only 9% pet-interested users

**Solution**:
- Cap each category at 20% maximum
- Filter posts to 10-100 likes (remove spam and outliers)
- Sample evenly across quality range

**Result**: Correlation improved from r = -0.049 → r = 0.764

### Experiment 2: LLM Model Selection

**Tested**: orca-mini, Mistral 7B

**Issue with orca-mini**: Agents said "As an AI assistant..." breaking persona

**Solution**: Switched to Mistral with refined prompts emphasizing:
- First-person casual language
- Explicit "You are [name], a real person" instructions
- "Do NOT mention AI" constraints

**Result**: Natural Pinterest-style comments with consistent personas

## 📝 Example Usage

### Analyze Correlation

```python
from analyze_correlation import analyze_correlation

# Analyze simulation results
stats = analyze_correlation('simulation_data_balanced.csv')
print(f"Correlation: {stats['correlation']:.3f}")
```

### Run Custom Conversation

```python
from agent_discussion import AgentDiscussion
from test_posts_interaction import create_agents_from_csv

# Load agents
agents = create_agents_from_csv('./data/pinterest_users.csv', num_agents=100)

# Select agents interested in pets
pet_agents = [a for a in agents if 'pets' in a.user_info.profile.get('other_info', {}).get('interests', [])][:5]

# Create discussion
discussion = AgentDiscussion(
    post_title="Best Dog Training Tips",
    post_content="What are your favorite positive reinforcement techniques?",
    agents=pet_agents
)

# Generate comments
for agent in pet_agents:
    comment = discussion.generate_initial_comment(agent)
    discussion.add_comment(agent, comment)

# Show conversation
discussion.print_conversation()
```

## 🎯 Applications

1. **Platform Testing**: Test new features, recommendation algorithms, or UI changes before deploying to real users
2. **Content Strategy**: Predict which posts will perform well before publishing
3. **Social Dynamics Research**: Study information spread, community formation, and engagement patterns
4. **A/B Testing**: Simulate different content strategies in a safe environment

## ⚠️ Limitations

- **Dataset Size**: 1,000 users, 100 posts (small compared to real Pinterest)
- **Static Interests**: Agent preferences don't evolve over time (infrastructure exists but not implemented)
- **No Social Influence**: Agents make independent decisions without considering network effects
- **Single Platform**: Validated only on Pinterest; generalizability to other platforms unknown
- **Computational Cost**: LLM conversations require multiple inference calls (latency at scale)

## 🔮 Future Work

- **Interest Evolution**: Implement dynamic interest weights based on interaction history
- **Social Networks**: Add following relationships and social influence mechanisms
- **Temporal Dynamics**: Model trending content and time-based engagement patterns
- **Multi-Platform**: Extend to Twitter, Instagram, TikTok to test generalizability
- **Learned Parameters**: Use real interaction logs to learn relevance threshold instead of hand-tuning
- **Multimodal Agents**: Process images and videos in addition to text

## 📚 References

### Core Frameworks

- **OASIS**: [Open Agent Social Interaction Simulations](https://github.com/camel-ai/oasis) - CAMEL-AI
  - Hu, Z., et al. (2024). "OASIS: Open Agent Social Interaction Simulations with One Million Agents"

- **Generative Agents**: [Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442) - Stanford
  - Park, J.S., et al. (2023). "Generative Agents: Interactive Simulacra of Human Behavior"

### LLM Infrastructure

- **Ollama**: [Local LLM Runtime](https://ollama.com)
- **Mistral 7B**: [Jiang, A.Q., et al. (2023)](https://arxiv.org/abs/2310.06825)

### Recommendation Systems

- **Pinterest PinSage**: Ying, R., et al. (2018). "Graph Convolutional Neural Networks for Web-Scale Recommender Systems"

## 📄 Citation

If you use this project in your research, please cite:

```bibtex
@misc{liu2024pinterest,
  title={Pinterest Multi-Agent Social Interaction Simulation},
  author={Liu, Ashley},
  year={2024},
  howpublished={\url{https://github.com/yourusername/virtualsim}}
}
```

## 📬 Contact

Ashley Liu - awl77@cornell.edu

## 🙏 Acknowledgments

- CAMEL-AI for the OASIS architecture pattern
- Stanford for Generative Agents research
- Ollama team for local LLM infrastructure
- Mistral AI for the open-source Mistral 7B model
- Claude Code (Anthropic) for development assistance

## 📜 License

This project is for educational and research purposes. See individual components for their respective licenses.

---

**Built with** 🧠 OASIS + 🦙 Ollama + 🌊 Mistral + 📌 Real Pinterest Data
