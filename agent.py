"""
Pinterest Agent - Represents a Pinterest user with interests and personality.
Uses Ollama for local LLM inference (no API costs, no rate limits).
Includes simple memory and interest evolution inspired by Generative Agents.
"""
from typing import List, Dict, Optional
import requests
import json
import time

from user_info import UserInfo

# Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"
# OLLAMA_MODEL = "mistral"  # Can also use: llama2, neural-chat, etc.
OLLAMA_MODEL = "orca-mini"

class OllamaClient:
    """Simple Ollama API client."""

    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model

    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """
        Generate text using Ollama.

        Args:
            prompt: Text prompt
            temperature: Creativity (0.0-1.0)
            max_tokens: Maximum response length

        Returns:
            Generated text
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "stream": False,
                },
                timeout=300,  # Increased from 60 to 300 seconds (5 minutes)
            )
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running: ollama serve"
            )
        except requests.exceptions.Timeout:
            raise Exception(
                f"Ollama timeout after 5 minutes. Model is too slow for your hardware. "
                "Try a faster model: ollama pull orca-mini"
            )
        except Exception as e:
            raise Exception(f"Ollama error: {e}")


class PinterestAgent:
    """
    An agent that simulates a Pinterest user.
    Uses Ollama for local LLM inference.
    """

    def __init__(self, agent_id: int, user_info: UserInfo, ollama_client: Optional[OllamaClient] = None):
        """
        Initialize PinterestAgent.

        Args:
            agent_id: Unique agent identifier
            user_info: UserInfo object with agent's identity and personality
            ollama_client: Optional OllamaClient (creates default if not provided)
        """
        self.agent_id = agent_id
        self.user_info = user_info
        self.following: List[int] = []  # IDs of agents this agent follows
        self.followers: List[int] = []  # IDs of agents following this agent
        self.liked_pins: List[str] = []  # IDs of pins this agent liked
        self.created_pins: List[str] = []  # IDs of pins this agent created
        self.comments: Dict[str, List[str]] = {}  # pin_id -> list of comments

        # Initialize Ollama client
        self.ollama_client = ollama_client or OllamaClient()

        # === SIMPLE MEMORY (Generative Agents inspired) ===
        # Track recent interactions for learning and evolution
        self.memory: List[Dict] = []  # Stores recent interactions

        # === INTEREST EVOLUTION ===
        # Track dynamic interest weights (starts at 1.0 for all interests)
        initial_interests = self.user_info.profile.get('other_info', {}).get('interests', [])
        self.interest_weights: Dict[str, float] = {
            interest: 1.0 for interest in initial_interests
        }

    def observe_environment(self, env) -> str:
        """
        Observe the current environment state (OASIS pattern).

        Args:
            env: PinterestEnvironment instance

        Returns:
            Text description of the environment
        """
        return env.to_text_prompt(self.agent_id)

    def decide_action(
        self, environment_text: str, available_pins: List[Dict], other_agents: List["PinterestAgent"]
    ) -> Dict:
        """
        Decide what action to take based on environment observation.

        Args:
            environment_text: Text description of the environment (from observe_environment)
            available_pins: List of available pins
            other_agents: List of other agents in the simulation

        Returns:
            Dict with action type and parameters
        """
        # Filter out own pins
        other_pins = [p for p in available_pins if p["creator_id"] != self.agent_id]

        # Simple decision logic based on what's available
        # Prioritize interaction with existing pins over creating new ones
        if other_pins:
            # 60% of the time, interact with available pins
            import random
            if random.random() < 0.6:
                return self._decide_interaction(other_pins)

        # Otherwise create a new pin
        return self._decide_create_pin()

    def _decide_interaction(self, other_pins: List[Dict]) -> Dict:
        """Decide to like, comment, or follow based on available pins."""
        import random

        if not other_pins:
            return {"action": "DO_NOTHING"}

        # Pick a random pin to interact with
        pin = random.choice(other_pins)

        # Decide interaction type
        action_choice = random.random()
        if action_choice < 0.5:
            # Like the pin
            return {
                "action": "LIKE_PIN",
                "pin_id": pin["pin_id"]
            }
        else:
            # Comment on the pin
            return {
                "action": "COMMENT",
                "pin_id": pin["pin_id"],
                "comment": f"Great pin about {pin['title']}!"
            }

    def _decide_create_pin(self) -> Dict:
        """Decide to create a new pin."""
        other_info = self.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        primary_interest = interests[0] if interests else "lifestyle"

        return {
            "action": "CREATE_PIN",
            "title": f"My {primary_interest.title()} Collection",
            "description": f"Sharing my favorite {primary_interest} content and inspiration."
        }

    def _old_decide_action_llm(
        self, environment_text: str, available_pins: List[Dict], other_agents: List["PinterestAgent"]
    ) -> Dict:
        """Old LLM-based decision (kept for reference)."""
        # Build context using UserInfo system message
        system_message = self.user_info.to_system_message()

        # Combine system message with environment observation
        context = f"{system_message}\n\n{environment_text}"

        # Filter out own pins for instructions
        other_pins = [p for p in available_pins if p["creator_id"] != self.agent_id]
        own_pins = [p for p in available_pins if p["creator_id"] == self.agent_id]

        context += "\n\n## YOUR OPTIONS THIS TURN\n"
        context += "Choose ONE action:\n"
        context += "1. CREATE_PIN\n"
        context += "2. LIKE_PIN\n"
        context += "3. COMMENT\n"
        context += "4. FOLLOW\n"
        context += "5. DO_NOTHING\n"

        if own_pins:
            context += f"\nTIP: Interact with OTHER people's pins instead of your own!\n"

        context += "\n## PINS YOU CAN LIKE/COMMENT ON\n"
        if other_pins:
            for i, pin in enumerate(other_pins[:3], 1):
                context += f"{i}. ({pin['pin_id'][:8]}...) {pin['title']}\n"

        context += "\n## RESPONSE\n"
        context += 'JSON only: {"action": "ACTION_NAME", "pin_id": "..." (if needed)}'

        try:
            # Call Ollama to decide action
            prompt = f"On Pinterest. Choose ONE action.\n\n{context}"
            response_text = self.ollama_client.generate(prompt, temperature=0.7, max_tokens=150)

            # Parse JSON response
            try:
                decision = json.loads(response_text)
            except json.JSONDecodeError:
                # Try to extract JSON from response
                import re

                # Try to find complete JSON object
                json_match = re.search(r"\{[\s\S]*\}", response_text)
                if json_match:
                    try:
                        decision = json.loads(json_match.group())
                    except json.JSONDecodeError:
                        # If still fails, try to fix common issues
                        decision = self._fix_and_parse_json(json_match.group())
                else:
                    # Fallback to default action
                    decision = {"action": "DO_NOTHING"}

            return decision

        except Exception as e:
            # Silent error handling - just default to DO_NOTHING
            return {"action": "DO_NOTHING"}

    def _fix_and_parse_json(self, json_str: str) -> Dict:
        """Try to fix and parse malformed JSON."""
        try:
            # Try basic fixes
            json_str = json_str.replace("'", '"')  # Single quotes to double
            json_str = json_str.replace('\n', ' ')  # Remove newlines
            return json.loads(json_str)
        except:
            return {"action": "DO_NOTHING"}

    def create_pin(self, title: str, description: str) -> Dict:
        """Generate pin content based on agent's interests."""
        other_info = self.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        personality = other_info.get("user_profile", "")

        # Pick the strongest interest to focus on
        primary_interest = interests[0] if interests else "lifestyle"

        prompt = f"""You are {self.user_info.name}, a Pinterest user with strong interests in: {primary_interest}, {", ".join(interests[1:])}
Your personality: {personality}

IMPORTANT: Your pins should reflect YOUR specific interests, NOT generic topics.
Focus on {primary_interest} as the main theme.

Create a unique Pinterest pin about something you're genuinely interested in:
- Title: A specific, catchy pin title about {primary_interest}
- Description: An engaging description (2-3 sentences) that shows YOUR authentic interest

Make it personal and authentic. Respond ONLY with valid JSON:
{{"title": "...", "description": "..."}}"""

        try:
            response_text = self.ollama_client.generate(prompt, temperature=0.8, max_tokens=200)

            # Parse JSON response
            try:
                pin_content = json.loads(response_text)
            except json.JSONDecodeError:
                import re

                json_match = re.search(r"\{[\s\S]*\}", response_text)
                if json_match:
                    try:
                        pin_content = json.loads(json_match.group())
                    except json.JSONDecodeError:
                        pin_content = self._fix_and_parse_json(json_match.group())
                else:
                    # Fallback values
                    pin_content = {"title": title or "Untitled Pin", "description": description or "No description"}

            return {"title": pin_content.get("title", title or "Untitled Pin"), "description": pin_content.get("description", description or "No description")}

        except Exception:
            # Silently return fallback values
            return {"title": title or "Untitled Pin", "description": description or "No description"}

    def generate_comment(self, pin: Dict) -> str:
        """Generate a comment on a pin based on agent's interests."""
        other_info = self.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        personality = other_info.get("user_profile", "")

        prompt = f"""
You are {self.user_info.name}, a Pinterest user with interests in: {", ".join(interests)}
Your personality: {personality}

You just saw this pin:
Title: {pin["title"]}
Description: {pin["description"]}

Write a brief, authentic comment (1-2 sentences) that this user would make.
Just return the comment text, nothing else. Be genuine and relevant to the pin.
"""

        try:
            response_text = self.ollama_client.generate(prompt, temperature=0.7, max_tokens=100)
            # Return first non-empty line as comment
            lines = [line.strip() for line in response_text.strip().split('\n') if line.strip()]
            return lines[0] if lines else "Nice pin!"
        except Exception:
            # Silently return default comment
            return "Nice pin!"

    # === MEMORY & INTEREST EVOLUTION METHODS ===

    def record_interaction(self, action_type: str, post_id: str, post_categories: List[str],
                          post_title: str = ""):
        """
        Record an interaction in the agent's memory (simple version of Generative Agents).

        Args:
            action_type: Type of action ('like', 'comment', 'create')
            post_id: ID of the post interacted with
            post_categories: Categories of the post
            post_title: Title of the post
        """
        interaction = {
            'timestamp': time.time(),
            'action': action_type,
            'post_id': post_id,
            'categories': post_categories,
            'title': post_title
        }

        self.memory.append(interaction)

        # Keep memory manageable - only store last 50 interactions
        if len(self.memory) > 50:
            self.memory = self.memory[-50:]

    def evolve_interests(self, recency_window_hours: int = 24):
        """
        Update interest weights based on recent engagement (Generative Agents inspired).

        Interests that the agent engages with more frequently get higher weights.
        This makes agents gradually shift their behavior based on what they like.

        Args:
            recency_window_hours: How many hours back to look in memory
        """
        if not self.memory:
            return

        # Get recent interactions
        current_time = time.time()
        cutoff_time = current_time - (recency_window_hours * 3600)
        recent_interactions = [
            m for m in self.memory
            if m['timestamp'] >= cutoff_time
        ]

        if not recent_interactions:
            return

        # Count category engagement
        category_counts = {}
        for interaction in recent_interactions:
            for category in interaction.get('categories', []):
                category_lower = category.lower()
                category_counts[category_lower] = category_counts.get(category_lower, 0) + 1

        # Map categories to interests and update weights
        for interest in self.interest_weights.keys():
            interest_lower = interest.lower()

            # Check if this interest matches engaged categories
            engagement_count = 0
            for category, count in category_counts.items():
                # Simple matching - if interest keyword appears in category
                if interest_lower in category or category in interest_lower:
                    engagement_count += count

            # Update weight based on engagement
            # Weight increases with engagement, but caps at 2.0 to prevent extreme bias
            if engagement_count > 0:
                # Increase weight: more engagement = higher weight
                boost = min(0.1 * engagement_count, 1.0)  # Cap boost at +1.0
                self.interest_weights[interest] = min(
                    self.interest_weights[interest] + boost,
                    2.0  # Max weight of 2.0
                )
            else:
                # Slight decay for unused interests (down to min of 0.5)
                self.interest_weights[interest] = max(
                    self.interest_weights[interest] - 0.05,
                    0.5  # Min weight of 0.5
                )

    def get_weighted_interests(self) -> List[tuple]:
        """
        Get interests sorted by current weight (most interested first).

        Returns:
            List of (interest, weight) tuples sorted by weight descending
        """
        return sorted(
            self.interest_weights.items(),
            key=lambda x: x[1],
            reverse=True
        )

    def get_memory_summary(self, num_recent: int = 10) -> str:
        """
        Get a summary of recent interactions for debugging/analysis.

        Args:
            num_recent: Number of recent interactions to include

        Returns:
            Human-readable summary of recent memory
        """
        if not self.memory:
            return "No interactions yet"

        recent = self.memory[-num_recent:]
        summary = f"Recent {len(recent)} interactions:\n"
        for mem in recent:
            summary += f"  - {mem['action']}: {mem['title'][:30]}... ({', '.join(mem['categories'][:2])})\n"

        return summary
