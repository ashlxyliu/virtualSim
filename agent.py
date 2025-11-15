"""
Pinterest Agent - Represents a Pinterest user with interests and personality.
"""
from typing import List, Dict, Optional
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

from user_info import UserInfo

load_dotenv()


class PinterestAgent:
    """
    An agent that simulates a Pinterest user.
    """
    
    def __init__(self, agent_id: int, user_info: UserInfo):
        """
        Initialize PinterestAgent.
        
        Args:
            agent_id: Unique agent identifier
            user_info: UserInfo object with agent's identity and personality
        """
        self.agent_id = agent_id
        self.user_info = user_info
        self.following: List[int] = []  # IDs of agents this agent follows
        self.followers: List[int] = []  # IDs of agents following this agent
        self.liked_pins: List[str] = []  # IDs of pins this agent liked
        self.created_pins: List[str] = []  # IDs of pins this agent created
        self.comments: Dict[str, List[str]] = {}  # pin_id -> list of comments
        
        # Initialize Gemini AI
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables. Please set it in your .env file or export it.")
        genai.configure(api_key=api_key)
        
        # Find an available model
        try:
            models = list(genai.list_models())
            available_models = [m.name.replace('models/', '') for m in models 
                              if 'generateContent' in m.supported_generation_methods]
            preferred_models = ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-1.5-flash', 
                              'gemini-1.5-pro', 'gemini-pro', 'gemini-flash-latest']
            model_name = None
            for pref in preferred_models:
                if pref in available_models:
                    model_name = pref
                    break
            if not model_name and available_models:
                model_name = available_models[0]
            if not model_name:
                model_name = 'gemini-pro'
        except Exception:
            model_name = 'gemini-pro'
        
        self.model = genai.GenerativeModel(model_name)
        self.model_name = model_name
    
    def decide_action(self, available_pins: List[Dict], other_agents: List['PinterestAgent']) -> Dict:
        """
        Decide what action to take based on available content and agent's interests.
        
        Args:
            available_pins: List of available pins with structure:
                {'pin_id': str, 'creator_id': int, 'title': str, 'description': str, 'likes': int}
            other_agents: List of other agents in the simulation
        
        Returns:
            Dict with action type and parameters
        """
        # Build context using UserInfo system message
        system_message = self.user_info.to_system_message()
        
        # Build context about available pins
        context = f"{system_message}\n\nYou are browsing Pinterest and can see the following pins:"
        
        # Filter out own pins
        other_pins = [p for p in available_pins if p['creator_id'] != self.agent_id]
        own_pins = [p for p in available_pins if p['creator_id'] == self.agent_id]
        
        # Show other people's pins first
        for i, pin in enumerate(other_pins[:5]):
            context += f"\n{i+1}. Pin ID: {pin['pin_id']} by Agent {pin['creator_id']}: '{pin['title']}' - {pin['description']} (Likes: {pin['likes']})"
        
        if own_pins:
            context += f"\n\n(You also have {len(own_pins)} pin(s) you created, but you should interact with other people's content)"
        
        context += "\n\nWhat would you like to do? You can:"
        context += "\n1. CREATE_PIN - Create a new pin about something you're interested in"
        context += "\n2. LIKE_PIN - Like a pin that interests you (MUST use the exact pin_id from the list above, and NOT your own pins)"
        context += "\n3. COMMENT - Comment on a pin (MUST use the exact pin_id from the list above, and NOT your own pins)"
        context += "\n4. FOLLOW - Follow another user (specify agent_id)"
        context += "\n5. DO_NOTHING - Just browse without taking action"
        
        context += "\n\nIMPORTANT RULES:"
        context += "\n- Do NOT like or comment on your own pins (pins you created)"
        context += "\n- If you choose LIKE_PIN or COMMENT, you MUST use one of the exact pin_id values from OTHER people's pins listed above"
        context += "\n- Try to interact with content that aligns with your interests OR explore new interests"
        context += "\n\nRespond in JSON format: {\"action\": \"ACTION_TYPE\", \"pin_id\": \"...\" (if applicable, must be from list above), \"agent_id\": ... (if applicable), \"title\": \"...\" (if creating pin), \"description\": \"...\" (if creating pin), \"comment\": \"...\" (if commenting)}"
        
        try:
            import time
            max_retries = 3
            retry_delay = 2
            
            for attempt in range(max_retries):
                try:
                    try:
                        response = self.model.generate_content(
                            f"You are a Pinterest user making decisions about what content to interact with. Always respond with valid JSON.\n\n{context}",
                            generation_config=genai.types.GenerationConfig(
                                temperature=0.7,
                                response_mime_type="application/json"
                            )
                        )
                    except Exception:
                        # Fallback
                        response = self.model.generate_content(
                            f"You are a Pinterest user making decisions about what content to interact with. Always respond with valid JSON.\n\n{context}\n\nIMPORTANT: Respond ONLY with valid JSON, no other text.",
                            generation_config=genai.types.GenerationConfig(temperature=0.7)
                        )
                    break  # Success, exit retry loop
                except Exception as e:
                    error_str = str(e)
                    if "429" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower():
                        if attempt < max_retries - 1:
                            import re
                            delay_match = re.search(r'retry_delay.*?seconds.*?(\d+)', error_str)
                            if delay_match:
                                retry_delay = int(delay_match.group(1)) + 1
                            else:
                                retry_delay = min(60, retry_delay * 2)
                            
                            print(f"  ⏳ Rate limit hit, waiting {retry_delay}s before retry {attempt + 1}/{max_retries}...")
                            time.sleep(retry_delay)
                            continue
                        else:
                            raise
                    else:
                        raise
            
            # Extract JSON from response
            response_text = response.text.strip()
            # Try to parse directly
            try:
                decision = json.loads(response_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text)
                if json_match:
                    decision = json.loads(json_match.group())
                else:
                    raise ValueError(f"Could not parse JSON from response: {response_text[:100]}")
            
            return decision
            
        except Exception as e:
            print(f"Error in agent decision: {e}")
            return {"action": "DO_NOTHING"}
    
    def create_pin(self, title: str, description: str) -> Dict:
        """Generate pin content based on agent's interests."""
        other_info = self.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        personality = other_info.get("user_profile", "")
        
        prompt = f"""
        You are {self.user_info.name}, a Pinterest user with interests in: {', '.join(interests)}
        Your personality: {personality}
        
        Create a Pinterest pin with:
        - Title: {title if title else 'something related to your interests'}
        - Description: {description if description else 'an engaging description'}
        
        Make it authentic to your interests and personality. Respond in JSON:
        {{"title": "...", "description": "..."}}
        """
        
        try:
            import time
            max_retries = 3
            retry_delay = 2
            
            for attempt in range(max_retries):
                try:
                    try:
                        response = self.model.generate_content(
                            f"You create Pinterest pins. Always respond with valid JSON.\n\n{prompt}",
                            generation_config=genai.types.GenerationConfig(
                                temperature=0.8,
                                response_mime_type="application/json"
                            )
                        )
                    except Exception:
                        # Fallback
                        response = self.model.generate_content(
                            f"You create Pinterest pins. Always respond with valid JSON.\n\n{prompt}\n\nIMPORTANT: Respond ONLY with valid JSON, no other text.",
                            generation_config=genai.types.GenerationConfig(temperature=0.8)
                        )
                    break  # Success
                except Exception as e:
                    error_str = str(e)
                    if "429" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower():
                        if attempt < max_retries - 1:
                            import re
                            delay_match = re.search(r'retry_delay.*?seconds.*?(\d+)', error_str)
                            if delay_match:
                                retry_delay = int(delay_match.group(1)) + 1
                            else:
                                retry_delay = min(60, retry_delay * 2)
                            time.sleep(retry_delay)
                            continue
                        else:
                            raise
                    else:
                        raise
            
            # Extract JSON from response
            response_text = response.text.strip()
            try:
                pin_content = json.loads(response_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text)
                if json_match:
                    pin_content = json.loads(json_match.group())
                else:
                    raise ValueError(f"Could not parse JSON from response: {response_text[:100]}")
            return {
                "title": pin_content.get("title", title),
                "description": pin_content.get("description", description)
            }
        except Exception as e:
            print(f"Error creating pin: {e}")
            return {"title": title or "Untitled Pin", "description": description or "No description"}
    
    def generate_comment(self, pin: Dict) -> str:
        """Generate a comment on a pin based on agent's interests."""
        other_info = self.user_info.profile.get("other_info", {})
        interests = other_info.get("interests", [])
        personality = other_info.get("user_profile", "")
        
        prompt = f"""
        You are {self.user_info.name}, a Pinterest user with interests in: {', '.join(interests)}
        Your personality: {personality}
        
        You just saw this pin:
        Title: {pin['title']}
        Description: {pin['description']}
        
        Write a brief, authentic comment (1-2 sentences) that this user would make.
        Just return the comment text, nothing else.
        """
        
        try:
            import time
            max_retries = 3
            retry_delay = 2
            
            for attempt in range(max_retries):
                try:
                    response = self.model.generate_content(
                        f"You write Pinterest comments. Be brief and authentic.\n\n{prompt}",
                        generation_config=genai.types.GenerationConfig(
                            temperature=0.7
                        )
                    )
                    break  # Success
                except Exception as e:
                    error_str = str(e)
                    if "429" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower():
                        if attempt < max_retries - 1:
                            import re
                            delay_match = re.search(r'retry_delay.*?seconds.*?(\d+)', error_str)
                            if delay_match:
                                retry_delay = int(delay_match.group(1)) + 1
                            else:
                                retry_delay = min(60, retry_delay * 2)
                            time.sleep(retry_delay)
                            continue
                        else:
                            raise
                    else:
                        raise
            
            return response.text.strip()
        except Exception as e:
            print(f"Error generating comment: {e}")
            return "Nice pin!"

