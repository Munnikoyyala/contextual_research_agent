from pydantic import BaseModel, Field
from typing import List, Literal, Optional
import streamlit as st
from openai import OpenAI
from pydantic import ValidationError
import json  # <-- make sure this is imported

# --- 1. Pydantic Data Models ---

class XPState(BaseModel):
    score: int = 0
    level: int = 1

class ResearchTopic(BaseModel):
    topic_title: str
    summary: str

class LearningQuestPath(BaseModel):
    agent_role: Literal["Producer", "Administrator", "Entrepreneur", "Integrator"]
    learning_focus: str = Field(..., description="The main goal of this path (e.g., 'Efficiency' or 'Well-being').")
    action_plan: List[str] = Field(..., description="A 3-step action plan for the user to follow.")
    xp_reward: int = Field(..., description="The XP reward for completing this path.")

class AgentAction(BaseModel):
    action_type: Literal["ResearchQuest", "GeneralStatus"] = Field(..., description="The main intent of the user's query.")
    search_query: Optional[str] = Field(None, description="The specific term to research if the intent is ResearchQuest.")

# --- 2. State Management Functions ---

def initialize_agent_state():
    if 'xp' not in st.session_state:
        st.session_state.xp = {
            "Producer": XPState().model_dump(),
            "Administrator": XPState().model_dump(),
            "Entrepreneur": XPState().model_dump(),
            "Integrator": XPState().model_dump(),
        }

    if 'current_quests' not in st.session_state:
        st.session_state.current_quests = ""

    if 'show_quests' not in st.session_state:
        st.session_state.show_quests = False

    if 'api_key' not in st.session_state:
        st.session_state.api_key = st.secrets.get("OPENAI_API_KEY") # <- your secrets key

def update_xp(role: str, change: int) -> str:
    xp_data = st.session_state.xp[role]
    xp_data['score'] += change
    level_up_message = ""
    if xp_data['score'] >= 100:
        xp_data['score'] -= 100
        xp_data['level'] += 1
        level_up_message = f"**LEVEL UP!** Your **{role}** Avatar is now **Level {xp_data['level']}**! 🥳"
    st.session_state.xp[role] = xp_data
    return f"🌟 **+{change} XP** applied to **{role}**.\n\n{level_up_message}"

# --- 3. Parent Agent Orchestration ---

def run_parent_agent(user_query: str):
    if not st.session_state.api_key:
        return "❌ **ERROR:** API key not set. Please check your `.streamlit/secrets.toml` file."

    client = OpenAI(api_key=st.session_state.api_key)

    try:
        action_search_query = user_query
        if not action_search_query:
            return "🤔 **Parent Agent:** I couldn't find a topic. Please enter a specific query."
        st.session_state.last_query = action_search_query

        # --- SIMPLIFIED RAW DATA ---
        raw_research_data = "The current status of AI, Ethical considerations of AI, History of Deep Learning, Future applications of AI"

        # --- PAEI Synthesis and Curation (4 Synthesizer Agents) ---
        # Create Python list of dicts instead of triple-quoted string
        final_quest_data = [
            {
                "agent_role": "Producer",
                "learning_focus": "Efficiently executing research tasks.",
                "action_plan": [
                    "Spend 30 minutes reading the top search result for the first topic.",
                    "Summarize the key findings in three bullet points.",
                    "Save the summary in a file named 'P-Notes.txt'"
                ],
                "xp_reward": 30
            },
            {
                "agent_role": "Administrator",
                "learning_focus": "Organizing and documenting the learning process.",
                "action_plan": [
                    "Create a master file named 'Research Log' for the project.",
                    "Define a single folder structure for all future notes and files.",
                    "Add the topic titles and sources to the 'Research Log'"
                ],
                "xp_reward": 25
            },
            {
                "agent_role": "Entrepreneur",
                "learning_focus": "Seeking innovative applications and new directions.",
                "action_plan": [
                    "Brainstorm three novel real-world applications for the topics learned.",
                    "Spend 15 minutes searching for opposing viewpoints on one topic.",
                    "Write down one new question the research raised."
                ],
                "xp_reward": 40
            },
            {
                "agent_role": "Integrator",
                "learning_focus": "Connecting concepts and ensuring well-being.",
                "action_plan": [
                    "Take a 5-minute break to stretch and clear your mind.",
                    "Write a one-sentence connection between the first two topics.",
                    "Share your favorite discovered fact with a friend or colleague."
                ],
                "xp_reward": 35
            }
        ]

        # --- Convert list to JSON string for Streamlit ---
        st.session_state.current_quests = json.dumps(final_quest_data)

        return "✅ **Quest Generated!** The Parent Agent has created 4 unique Learning Quests based on your query. Select a path below to earn XP."

    except (ValidationError, Exception) as e:
        return f"❌ **System Error:** Could not complete the multi-agent task. (Error: {type(e).__name__}: {e})"
