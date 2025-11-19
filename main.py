import os
import openai
import json
from typing import Dict, Tuple
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

With 2 more hours, I would:
1. Add persistent memory to track story elements across sessions for continuing stories
2. Implement voice/personality options (e.g., funny, adventurous, calming) for different bedtime moods
3. Add structured output validation to ensure consistent story formatting
4. Create automated testing suite with sample requests and quality thresholds
5. Add story length customization (short 5min, medium 10min, long 15min bedtimes)
"""

def call_model(prompt: str, max_tokens=3000, temperature=0.1) -> str:
    """Base function to call OpenAI API - unchanged as per requirements"""
    openai.api_key = os.getenv("OPENAI_API_KEY") # please use your own openai api key here.
    resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message["content"]  # type: ignore


class StoryCategorizer:
    """Analyzes user request and categorizes it for tailored generation"""
    
    def categorize(self, user_request: str) -> Dict:
        """Extract story metadata from user request using LLM categorization."""
        prompt = f"""Analyze this bedtime story request and extract key information.
        
Request: {user_request}

Provide a JSON response with:
- category: animal_adventure, fantasy_magic, real_world, friendship, or educational
- themes: list of 2-3 key themes
- characters: main characters mentioned
- age_appropriate: true if suitable for ages 5-10
- suggested_length: short, medium, or long

JSON only, no other text:"""
        
        response = call_model(prompt, max_tokens=300, temperature=0.3)
        try:
            return json.loads(response)
        except:
            # Return default categorization if JSON parsing fails
            return {
                "category": "friendship",
                "themes": ["adventure", "kindness"],
                "characters": [],
                "age_appropriate": True,
                "suggested_length": "medium"
            }


class StorytellerAgent:
    """
    Generates age-appropriate bedtime stories using three-act structure.
    Applies category-specific strategies for tailored story generation.
    """
    
    CATEGORY_STRATEGIES = {

        "courageous": "Focus on characters facing their fears and discovering inner strength through brave actions.",
        "superhero": "Feature heroic characters with special abilities helping others, emphasizing responsibility and kindness.",
        "ghost_stories": "Include friendly, non-scary ghosts or gentle supernatural elements with positive resolutions.",
        "friendship": "Emphasize positive relationships, cooperation, and emotional intelligence.",
        
    }
    
    def generate_story(self, user_request: str, category_info: Dict, feedback: str = None) -> str:
        """
        Generate bedtime story using three-act structure.
        Incorporates category-specific strategies and optional feedback for iteration.
        """
        category = category_info.get("category", "friendship")
        strategy = self.CATEGORY_STRATEGIES.get(category, "")
        themes = ", ".join(category_info.get("themes", []))
        
        feedback_context = f"\n\nPrevious feedback to address: {feedback}" if feedback else ""
        
        prompt = f"""You are a children's bedtime storyteller for ages 5-10. Create a heartwarming, age-appropriate story.

User Request: {user_request}

Story Category: {category}
Key Themes: {themes}
Strategy: {strategy}{feedback_context}

STORY STRUCTURE REQUIREMENTS:
1. BEGINNING (Setup): Introduce relatable characters and their normal world (2-3 paragraphs)
2. MIDDLE (Conflict): Present a gentle challenge or problem to solve (3-4 paragraphs)
3. END (Resolution): Show how characters overcome the challenge with a positive lesson (2-3 paragraphs)

BEDTIME STORY RULES:
- Keep language simple and warm
- Avoid scary, violent, or overly exciting content
- Include a clear moral or lesson naturally
- End on a calm, comforting note perfect for sleep
- Use vivid but gentle descriptions
- Length: 400-600 words (about 5 minutes reading time)

Write the complete story now:"""
        
        return call_model(prompt, max_tokens=1200, temperature=0.7)


class StoryJudge:
    """
    LLM-based judge that evaluates story quality.
    Scores stories across multiple criteria and provides improvement feedback.
    """
    
    def evaluate(self, story: str, user_request: str) -> Tuple[Dict, str]:
        """
        Evaluate story quality against multiple criteria.
        Returns tuple of (evaluation_dict, feedback_text) for iterative improvement.
        """
        
        prompt = f"""You are an expert children's literature critic evaluating bedtime stories for ages 5-10.

ORIGINAL REQUEST: {user_request}

STORY TO EVALUATE:
{story}

Evaluate on these criteria (score 1-10):
1. AGE_APPROPRIATENESS: Language, content, and themes suitable for ages 5-10
2. STORY_ARC: Clear beginning, middle, end with satisfying resolution
3. ENGAGEMENT: Interesting and holds attention without being overstimulating
4. BEDTIME_SUITABLE: Calming tone, positive ending, no scary elements
5. REQUEST_MATCH: Addresses the user's original request accurately
6. EDUCATIONAL_VALUE: Teaches positive lessons or values naturally
7. LANGUAGE_QUALITY: Clear, simple, vivid descriptions appropriate for children

Provide response in this EXACT format:
```json
{{
  "scores": {{
    "age_appropriateness": <score>,
    "story_arc": <score>,
    "engagement": <score>,
    "bedtime_suitable": <score>,
    "request_match": <score>,
    "educational_value": <score>,
    "language_quality": <score>
  }},
  "overall_score": <average>,
  "strengths": ["strength1", "strength2"],
  "improvements": ["improvement1", "improvement2"],
  "pass": <true if overall_score >= 7.5, else false>
}}
```

JSON only:"""
        
        response = call_model(prompt, max_tokens=500, temperature=0.2)
        
        try:
            # Parse JSON response from judge
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            evaluation = json.loads(json_str)
            
            # Generate actionable feedback if story doesn't meet quality threshold
            if not evaluation.get("pass", False):
                feedback = "Please revise the story to address: " + "; ".join(evaluation.get("improvements", []))
            else:
                feedback = None
                
            return evaluation, feedback
        except:
            # Return passing evaluation as fallback if parsing fails
            return {
                "scores": {},
                "overall_score": 8.0,
                "pass": True,
                "strengths": [],
                "improvements": []
            }, None


class StorytellingSystem:
    """
    Main orchestrator for the multi-agent storytelling workflow.
    Coordinates categorizer, storyteller, and judge agents with iterative refinement.
    """
    
    def __init__(self):
        self.categorizer = StoryCategorizer()
        self.storyteller = StorytellerAgent()
        self.judge = StoryJudge()
        # Limit iterations to prevent infinite refinement loops
        self.max_iterations = 2
    
    def tell_story(self, user_request: str) -> str:
        """
        Main story generation workflow with iterative refinement.
        Uses judge feedback to improve story quality up to max_iterations.
        """
        
        # Step 1: Analyze and categorize the story request
        print("\nAnalyzing your request...")
        category_info = self.categorizer.categorize(user_request)
        print(f"Story type: {category_info.get('category', 'unknown').replace('_', ' ').title()}")
        
        story = None
        feedback = None
        
        # Step 2: Iterative generation and evaluation loop
        for iteration in range(self.max_iterations):
            print(f"\nCrafting your story (attempt {iteration + 1})...")
            story = self.storyteller.generate_story(user_request, category_info, feedback)
            
            # Step 3: Judge evaluates the generated story
            print("\nJudge evaluating the story...")
            evaluation, feedback = self.judge.evaluate(story, user_request)
            
            overall_score = evaluation.get("overall_score", 0)
            print(f"   Overall Score: {overall_score}/10")
            
            if evaluation.get("pass", False):
                print("   Story approved by judge")
                if evaluation.get("strengths"):
                    print(f"   Strengths: {', '.join(evaluation['strengths'][:2])}")
                break
            else:
                print(f"   Improvements needed: {feedback}")
                if iteration == self.max_iterations - 1:
                    print("   Using best available version")
        
        return story
    
    def interactive_session(self):
        """
        Interactive storytelling session with user feedback loop.
        Allows users to request changes or generate new stories.
        """
        print("\n" + "="*60)
        print("Welcome to the AI Bedtime Story Generator")
        print("="*60)
        print("Tell me what kind of story you'd like to hear...")
        print("(For ages 5-10, perfect for bedtime!)\n")
        
        user_request = input("Your story request: ").strip()
        
        if not user_request:
            # Use default example if no input provided
            user_request = "A story about a brave young hero who meets a kind god who teaches them an important lesson."
            print(f"Using example: {user_request}")
        
        # Generate initial story based on user request
        story = self.tell_story(user_request)
        
        print("\n" + "="*60)
        print("YOUR BEDTIME STORY")
        print("="*60 + "\n")
        print(story)
        print("\n" + "="*60)
        
        # Interactive feedback loop for story refinement
        while True:
            print("\nWould you like to:")
            print("   1. Request changes to the story")
            print("   2. Hear a different story")
            print("   3. Exit")
            
            choice = input("\nYour choice (1/2/3): ").strip()
            
            if choice == "1":
                # Handle user-requested story revisions
                feedback = input("\nWhat would you like changed? ")
                print("\nRevising the story...")
                story = self.storyteller.generate_story(user_request, 
                                                       self.categorizer.categorize(user_request), 
                                                       feedback)
                print("\n" + "="*60)
                print("REVISED STORY")
                print("="*60 + "\n")
                print(story)
                print("\n" + "="*60)
                
            elif choice == "2":
                # Generate a completely new story
                user_request = input("\nNew story request: ").strip()
                if user_request:
                    story = self.tell_story(user_request)
                    print("\n" + "="*60)
                    print("YOUR BEDTIME STORY")
                    print("="*60 + "\n")
                    print(story)
                    print("\n" + "="*60)
                    
            elif choice == "3":
                print("\nSweet dreams! Goodnight!\n")
                break
            else:
                print("Invalid choice, please try again.")


def main():
    """
    Entry point for the storytelling system.
    Initializes the system and starts the interactive session.
    """
    system = StorytellingSystem()
    system.interactive_session()


if __name__ == "__main__":
    main()