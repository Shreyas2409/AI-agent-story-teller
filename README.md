# AI Bedtime Storyteller - System Documentation

## 1. System Flow & Architecture
The following diagram illustrates the detailed interaction flow between the User, the Orchestrator, and the specialized AI agents (Categorizer, Storyteller, and Judge).

![System Structure Diagram](Stucture-Diagram.drawio.jpg)

## 2. System Explanation
This project utilizes a multi-agent workflow to generate high-quality, safe, and age-appropriate bedtime stories for children aged 5-10.

### Agents & Components
1.  **StoryCategorizer:**
    * Analyzes the raw user prompt to extract story metadata including category (e.g., "animal_adventure"), themes, and main characters.
    * Determines a specific narrative strategy (e.g., "Focus on characters facing their fears") based on the category to guide the tone.

2.  **StorytellerAgent:**
    * Generates the actual story text using a strict **Three-Act Structure** (Setup, Conflict, Resolution).
    * Adheres to age-appropriate constraints: simple language, no scary elements, and a 5-minute reading length.
    * Incorporates feedback from previous iterations if a rewrite is requested.

3.  **StoryJudge:**
    * Acts as a quality gatekeeper using an LLM-based evaluation metric.
    * Scores the story on a 1-10 scale for **Age Appropriateness**, **Story Arc**, **Engagement**, and **Bedtime Suitability**.
    * If the story fails (score < 7.5), it generates specific textual feedback for the Storyteller to address in the next loop.

4.  **StorytellingSystem (Orchestrator):**
    * Manages the generation loop, limiting revisions to a maximum of 2 iterations to prevent infinite loops while ensuring quality.
    * Handles the interactive user session, allowing for manual change requests or new story generation.

## 3. Future Improvements
*If I had spent 2 more hours on this project, I would have implemented:*

1.  **Persistent Memory:** Add persistent memory to track story elements across sessions for continuing stories.
2.  **Voice/Personality Options:** Implement voice/personality options (e.g., funny, adventurous, calming) for different bedtime moods.
3.  **Structured Output Validation:** Add structured output validation to ensure consistent story formatting.
4.  **Automated Testing:** Create an automated testing suite with sample requests and quality thresholds.
5.  **Length Customization:** Add story length customization (short 5min, medium 10min, long 15min bedtimes).
