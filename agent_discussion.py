"""
Agent Discussion System - Agents interact on controversial posts.
Simple, meaningful conversations that align with agent profiles.
"""
import json
from typing import List, Dict
from test_posts_interaction import create_agents_from_csv
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from ollama import Client as OllamaClient
    OLLAMA_AVAILABLE = True
except:
    OLLAMA_AVAILABLE = False
    print("⚠️  Ollama not available. Install with: pip install ollama")


class AgentDiscussion:
    """Manages conversational interactions between agents on a post."""

    def __init__(self, post_title: str, post_content: str, agents: List):
        self.post_title = post_title
        self.post_content = post_content
        self.agents = agents
        self.conversation_history = []
        self.agent_comments = {agent.agent_id: [] for agent in agents} 
        self.ollama = OllamaClient() if OLLAMA_AVAILABLE else None

    def get_agent_perspective(self, agent) -> str:
        """Get agent's background perspective for context."""
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        name = agent.user_info.name
        description = agent.user_info.description

        return f"Agent: {name}\nInterests: {', '.join(interests)}\nBackground: {description}"

    def generate_initial_comment(self, agent) -> str:
        """Generate agent's initial comment on the post."""

        if not self.ollama:
            return self._generate_simple_comment(agent)

        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        name = agent.user_info.name

        prompt = f"""You are {name}. You're scrolling through Pinterest and see this post.

YOUR INTERESTS: {', '.join(interests)}

POST: "{self.post_title}"
{self.post_content[:300]}

Write a natural, casual comment like a real person would. 1-2 sentences max.
Talk like you're texting a friend. Share your honest thoughts or experience.
Stay true to who you are and what you care about.

IMPORTANT: You are {name}, a real person. Do NOT mention AI. Do NOT break character.

Your comment:"""

        try:
            response = self.ollama.generate(
                model='mistral',
                prompt=prompt,
                options={'temperature': 0.7, 'num_predict': 80}
            )
            comment = response['response'].strip()
            comment = comment.strip('"\'')
            return comment
        except Exception as e:
            print(f"  LLM error for {name}: {e}")
            return self._generate_simple_comment(agent)

    def _generate_simple_comment(self, agent) -> str:
        """Fallback simple comment based on interests."""
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        name = agent.user_info.name

        if 'pets' in interests:
            return f"I've been making homemade food for my pets for years. It's definitely worth considering!"
        elif 'cooking' in interests:
            return f"Homemade is always better - you know exactly what's going into it."
        elif 'health' in interests or 'wellness' in interests:
            return f"Natural ingredients are so important. I'd love to know more about nutritional balance."
        else:
            return f"Interesting post! I'm curious about the benefits vs store-bought options."

    def generate_reply(self, agent, previous_comment: Dict, conversation_context: List[Dict]) -> str:
        """Generate agent's reply to another comment."""

        if not self.ollama:
            return self._generate_simple_reply(agent, previous_comment)

        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        name = agent.user_info.name

        context_str = "\n".join([
            f"{c['agent_name']}: {c['text']}"
            for c in conversation_context[-3:]  # Last 3 comments for context
        ])

        prompt = f"""You are {name}. You're in a Pinterest comment thread about "{self.post_title}".

YOUR INTERESTS: {', '.join(interests)}

RECENT COMMENTS:
{context_str}

{previous_comment['agent_name']} just said: "{previous_comment['text']}"

Write a quick, natural reply like you're chatting with someone. 1-2 sentences.
You can agree, disagree, share your experience, or ask something.
Be yourself and talk casually.

IMPORTANT: You are {name}, a real person. Do NOT mention AI. Do NOT break character.

Your reply:"""

        try:
            response = self.ollama.generate(
                model='mistral',
                prompt=prompt,
                options={'temperature': 0.7, 'num_predict': 80}
            )
            reply = response['response'].strip().strip('"\'')
            return reply
        except Exception as e:
            print(f"  LLM error for {name}: {e}")
            return self._generate_simple_reply(agent, previous_comment)

    def _generate_simple_reply(self, agent, previous_comment: Dict) -> str:
        """Fallback simple reply."""
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])

        if 'pets' in interests:
            return f"That's a great point! I've noticed similar things with my own pets."
        elif 'cooking' in interests:
            return f"Totally agree. The preparation time is worth it for quality."
        else:
            return f"Interesting perspective! I hadn't thought about it that way."

    def add_comment(self, agent, text: str, reply_to: int = None):
        """Add a comment to the conversation."""
        comment = {
            'id': len(self.conversation_history),
            'agent_id': agent.agent_id,
            'agent_name': agent.user_info.name,
            'text': text,
            'reply_to': reply_to,
            'interests': agent.user_info.profile.get('other_info', {}).get('interests', [])
        }

        self.conversation_history.append(comment)
        self.agent_comments[agent.agent_id].append(comment)

    def ask_user_question(self, question: str) -> List[str]:
        """User asks a follow-up question to the group."""

        print(f"\n{'='*80}")
        print(f"USER QUESTION: {question}")
        print('='*80)

        responses = []

        responding_agents = self.agents[:3]  # First 3 for simplicity

        for agent in responding_agents:
            if not self.ollama:
                response_text = f"As someone interested in {', '.join(agent.user_info.profile.get('other_info', {}).get('interests', []))}, I think this is worth exploring further."
            else:
                interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
                name = agent.user_info.name

                agent_previous = self.agent_comments[agent.agent_id]
                previous_context = "\n".join([f"You said: {c['text']}" for c in agent_previous[-2:]])

                prompt = f"""You are {name}. Someone in this Pinterest thread asked a question.

YOUR INTERESTS: {', '.join(interests)}

POST: "{self.post_title}"

WHAT YOU'VE SAID BEFORE:
{previous_context if previous_context else "This is your first time commenting."}

QUESTION: "{question}"

Answer naturally based on your interests and experience. 2-3 sentences.
Be helpful and genuine. Share what you actually know or think.
Stay consistent with what you said before.

IMPORTANT: You are {name}, a real person. Do NOT mention AI. Do NOT break character.

Your answer:"""

                try:
                    response = self.ollama.generate(
                        model='mistral',
                        prompt=prompt,
                        options={'temperature': 0.7, 'num_predict': 120}
                    )
                    response_text = response['response'].strip().strip('"\'')
                except Exception as e:
                    print(f"  LLM error for {name}: {e}")
                    response_text = f"Based on my experience with {interests[0] if interests else 'this topic'}, I think there are multiple factors to consider here."

            self.add_comment(agent, response_text, reply_to=None)
            responses.append({
                'agent': agent.user_info.name,
                'response': response_text
            })

            print(f"\n{agent.user_info.name}: {response_text}")

        return responses

    def print_conversation(self):
        """Display the full conversation thread."""
        print(f"\n{'='*80}")
        print(f"POST: {self.post_title}")
        print('='*80)
        print(f"{self.post_content[:200]}...")
        print()
        print(f"{'='*80}")
        print("CONVERSATION")
        print('='*80)

        for comment in self.conversation_history:
            prefix = "  └─ " if comment['reply_to'] is not None else ""
            print(f"\n{prefix}{comment['agent_name']} (interests: {', '.join(comment['interests'][:2])}):")
            print(f"{prefix}  {comment['text']}")

    def show_agent_history(self, agent_id: int):
        """Show all comments from a specific agent."""
        agent = next((a for a in self.agents if a.agent_id == agent_id), None)
        if not agent:
            print(f"Agent {agent_id} not found")
            return

        comments = self.agent_comments[agent_id]

        print(f"\n{'='*80}")
        print(f"CONVERSATION HISTORY: {agent.user_info.name}")
        print('='*80)
        print(f"Interests: {', '.join(agent.user_info.profile.get('other_info', {}).get('interests', []))}")
        print(f"Profile: {agent.user_info.description[:100]}...")
        print()

        if not comments:
            print("No comments yet.")
            return

        print(f"Total comments: {len(comments)}")
        print()

        for i, comment in enumerate(comments, 1):
            reply_indicator = f" (reply to comment #{comment['reply_to']})" if comment['reply_to'] is not None else ""
            print(f"{i}. {comment['text']}{reply_indicator}")
            print()


def run_discussion_demo():
    """Run a demo discussion on a controversial post."""

    print("="*80)
    print("AGENT DISCUSSION SYSTEM - DEMO")
    print("="*80)
    print()

    # Homemade pet food
    post_title = "Homemade Cat Food Recipes - Better Than Store-Bought?"
    post_content = """
    Making your own cat food at home can be healthier and more cost-effective than
    commercial options. You control the ingredients and avoid preservatives and fillers.
    However, it requires careful planning to ensure nutritional balance. What are your
    thoughts on homemade vs store-bought pet food?
    """

    print(f"Selected post: {post_title}\n")

    print("Loading agents...")
    users_csv = "./data/pinterest_users.csv"
    all_agents = create_agents_from_csv(users_csv, num_agents=100)

    # Select agents with relevant interests (pets, cooking, health)
    selected_agents = []
    for agent in all_agents:
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        if any(interest in ['pets', 'cooking', 'health', 'wellness', 'recipes', 'food'] for interest in interests):
            selected_agents.append(agent)
            if len(selected_agents) >= 5:
                break

    print(f"✓ Selected {len(selected_agents)} relevant agents\n")

    for agent in selected_agents:
        interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
        print(f"  - {agent.user_info.name}: {', '.join(interests[:3])}")

    print()

    # Create discussion
    discussion = AgentDiscussion(post_title, post_content, selected_agents)

    # Round 1
    print("\n" + "="*80)
    print("ROUND 1: INITIAL COMMENTS")
    print("="*80)

    for agent in selected_agents:
        print(f"\nGenerating comment from {agent.user_info.name}...")
        comment = discussion.generate_initial_comment(agent)
        discussion.add_comment(agent, comment)
        print(f"  ✓ {comment}")

    # Round 2
    print("\n" + "="*80)
    print("ROUND 2: REPLIES")
    print("="*80)

    # Agent 2 replies to Agent 1
    if len(selected_agents) >= 2:
        print(f"\n{selected_agents[1].user_info.name} replies to {selected_agents[0].user_info.name}...")
        reply = discussion.generate_reply(
            selected_agents[1],
            discussion.conversation_history[0],
            discussion.conversation_history
        )
        discussion.add_comment(selected_agents[1], reply, reply_to=0)
        print(f"  ✓ {reply}")

    # Agent 3 replies to previous discussion
    if len(selected_agents) >= 3:
        print(f"\n{selected_agents[2].user_info.name} joins the conversation...")
        reply = discussion.generate_reply(
            selected_agents[2],
            discussion.conversation_history[-1],
            discussion.conversation_history
        )
        discussion.add_comment(selected_agents[2], reply, reply_to=len(discussion.conversation_history)-1)
        print(f"  ✓ {reply}")

    discussion.print_conversation()

    return discussion, selected_agents


def interactive_session(discussion, agents):
    """Interactive session where user can ask questions."""

    print("\n" + "="*80)
    print("INTERACTIVE SESSION")
    print("="*80)
    print()
    print("Commands:")
    print("  - Type a question to ask the agents")
    print("  - Type 'history <agent_number>' to see an agent's comment history")
    print("  - Type 'show' to display the conversation")
    print("  - Type 'agents' to list all agents")
    print("  - Type 'quit' to exit")
    print()

    while True:
        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() == 'quit':
            print("Ending session. Goodbye!")
            break

        elif user_input.lower() == 'show':
            discussion.print_conversation()

        elif user_input.lower() == 'agents':
            print("\nActive Agents:")
            for i, agent in enumerate(agents):
                interests = agent.user_info.profile.get('other_info', {}).get('interests', [])
                print(f"  {i}. {agent.user_info.name} (ID: {agent.agent_id}) - {', '.join(interests[:3])}")

        elif user_input.lower().startswith('history'):
            parts = user_input.split()
            if len(parts) == 2 and parts[1].isdigit():
                agent_idx = int(parts[1])
                if 0 <= agent_idx < len(agents):
                    discussion.show_agent_history(agents[agent_idx].agent_id)
                else:
                    print(f"Agent number must be between 0 and {len(agents)-1}")
            else:
                print("Usage: history <agent_number>")

        else:
            # User asked a question
            discussion.ask_user_question(user_input)


if __name__ == "__main__":
    discussion, agents = run_discussion_demo()
    print("\n" + "="*80)
    print("Starting interactive session...")
    print("="*80)

    interactive_session(discussion, agents)
