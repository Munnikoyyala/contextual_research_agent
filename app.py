# app.py

import streamlit as st
import json
from pydantic import ValidationError
from agents import initialize_agent_state, run_parent_agent, update_xp, LearningQuestPath

# Initialize all state variables
initialize_agent_state()

# --- Display Functions ---

def display_xp_dashboard():
    """Displays the current XP status for all four PAEI Avatars."""
    st.sidebar.markdown("### 🏆 XP Dashboard (PAEI Avatars)")
    
    for role, data in st.session_state.xp.items():
        score = data['score']
        level = data['level']
        
        # Determine progress toward the next level (100 XP max)
        progress = score / 100
        
        st.sidebar.markdown(f"**Level {level} {role}**")
        st.sidebar.progress(progress)
        st.sidebar.caption(f"XP: **{score}/100** (Next Level: {100 - score} XP)")

# --- Main Streamlit App ---

st.set_page_config(layout="wide")
st.title(" Contextual Research Agent (CRA) MVP")
st.markdown("A modular, gamified system for turning broad topics into low-friction, PAEI-balanced learning quests.")

# Display the dashboard
display_xp_dashboard()

# User Input
st.markdown("### 💬 Start a Learning Quest")
user_input = st.text_input(
    "What topic do you want a focused learning path on?", 
    placeholder="e.g., 'The basics of quantum computing' or 'New trends in UI/UX design'",
    key="user_query"
)

if st.button("Generate Quest"):
    if user_input:
        with st.spinner(" Parent Agent is coordinating Research and Synthesizer Agents..."):
            # Run the core logic
            result = run_parent_agent(user_input)
            st.markdown("---")
            st.subheader("Agent Output")
            st.info(result)
            st.session_state.show_quests = True
            st.rerun() # FIXED: Used st.rerun()
    else:
        st.warning("Please enter a topic.")

# --- Quest Selection and Gamification ---

if st.session_state.get('show_quests'):
    st.markdown("## 🎯 Choose Your Learning Path")
    
    try:
        # Load the generated quests from the session state
        quests_data = json.loads(st.session_state.current_quests)
        
        for quest_json in quests_data:
            quest = LearningQuestPath(**quest_json)
            
            with st.expander(f"✨ **{quest.agent_role} Path** (Focus: {quest.learning_focus}) - **+{quest.xp_reward} XP**", expanded=False):
                st.markdown("**Action Plan:**")
                for i, step in enumerate(quest.action_plan):
                    st.write(f"{i+1}. {step}")
                
                # Button to simulate completion and reward XP
                if st.button(f"✅ I followed the {quest.agent_role} Path!", key=f"complete_{quest.agent_role}"):
                    xp_message = update_xp(quest.agent_role, quest.xp_reward)
                    st.success(f"Quest Complete! {xp_message}")
                    st.session_state.show_quests = False # Hide quests after completion
                    st.session_state.current_quests = ""
                    st.rerun() # FIXED: Used st.rerun()
                    
    # --- ERROR HANDLING FIX APPLIED HERE ---
    except json.JSONDecodeError as e:
        # Catches the crash if GPT-4 returns non-JSON text
        st.error(f"❌ **System Error:** The Parent Agent received non-standard data from the synthesizer. Please try the quest again. (Details: {e})")
        st.session_state.show_quests = False 
    except ValidationError as e:
         st.error(f"❌ **System Error:** Error validating structured data: {e}")

st.markdown("---")
st.caption("This MVP demonstrates the **Multi-Agent Swarm** (Research, 4x PAEI Synthesizers), **Structured Output**, and **Gamified Feedback** (XP).")