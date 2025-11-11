import streamlit as st
import anthropic
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="MindfulChat - Your Mental Health Companion",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main {
        background-color: #f0f8ff;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 20px;
        padding: 10px 24px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .assistant-message {
        background-color: #f1f8e9;
        margin-right: 20%;
    }
    .sidebar .element-container {
        background-color: #ffffff;
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    h1 {
        color: #2e7d32;
    }
    .mood-emoji {
        font-size: 2rem;
        cursor: pointer;
        margin: 5px;
        transition: transform 0.2s;
    }
    .mood-emoji:hover {
        transform: scale(1.2);
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "mood_history" not in st.session_state:
    st.session_state.mood_history = []
if "api_key" not in st.session_state:
    st.session_state.api_key = None

# Sidebar
with st.sidebar:
    st.title("🌱 MindfulChat")
    st.markdown("---")
    
    # API Key input
    st.subheader("⚙️ Setup")
    api_key = st.text_input(
        "Enter Anthropic API Key",
        type="password",
        value=st.session_state.api_key or "",
        help="Get your API key from https://console.anthropic.com/"
    )
    if api_key:
        st.session_state.api_key = api_key
    
    st.markdown("---")
    
    # Mood tracker
    st.subheader("😊 How are you feeling today?")
    mood_options = {
        "😄": "Very Happy",
        "🙂": "Good",
        "😐": "Neutral",
        "😔": "Sad",
        "😰": "Anxious"
    }
    
    cols = st.columns(5)
    for idx, (emoji, mood) in enumerate(mood_options.items()):
        with cols[idx]:
            if st.button(emoji, key=f"mood_{mood}", help=mood):
                st.session_state.mood_history.append({
                    "mood": mood,
                    "emoji": emoji,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                st.success(f"Mood logged: {mood}")
    
    st.markdown("---")
    
    # Resources
    st.subheader("📚 Helpful Resources")
    st.markdown("""
    **Crisis Helplines:**
    - National Suicide Prevention: 988
    - Crisis Text Line: Text HOME to 741741
    - SAMHSA National Helpline: 1-800-662-4357
    
    **Remember:**
    - This is a supportive tool, not a replacement for professional help
    - If you're in crisis, please reach out to emergency services
    """)
    
    st.markdown("---")
    
    # Clear conversation
    if st.button("🔄 Start New Conversation"):
        st.session_state.messages = []
        st.rerun()
    
    # Show mood history
    if st.session_state.mood_history:
        st.subheader("📊 Recent Moods")
        for entry in st.session_state.mood_history[-5:]:
            st.text(f"{entry['emoji']} {entry['mood']} - {entry['timestamp']}")

# Main content
st.title("🌱 MindfulChat - Your Mental Health Companion")
st.markdown("*A safe space to express your feelings and get support*")
st.markdown("---")

# Important disclaimer
with st.expander("⚠️ Important Information - Please Read"):
    st.warning("""
    **This app is for support and companionship only:**
    - I'm an AI assistant, not a licensed therapist or medical professional
    - This is not a substitute for professional mental health care
    - If you're experiencing a mental health crisis, please contact emergency services or a crisis helpline
    - For ongoing support, please consult with a qualified mental health professional
    
    **Your Privacy:**
    - Conversations are stored only in your current session
    - No data is saved after you close the app
    """)

# Check if API key is provided
if not st.session_state.api_key:
    st.info("👈 Please enter your Anthropic API key in the sidebar to start chatting.")
    st.stop()

# Display chat messages
for message in st.session_state.messages:
    role_class = "user-message" if message["role"] == "user" else "assistant-message"
    icon = "🧑" if message["role"] == "user" else "🌱"
    
    st.markdown(f"""
        <div class="chat-message {role_class}">
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                <span style="font-size: 1.5rem; margin-right: 0.5rem;">{icon}</span>
                <strong>{'You' if message["role"] == "user" else 'MindfulChat'}</strong>
            </div>
            <div>{message["content"]}</div>
        </div>
    """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Share what's on your mind... I'm here to listen 💚")

if user_input:
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Create system prompt for mental health support
    system_prompt = """You are a compassionate, empathetic mental health support companion. Your role is to:

1. Listen actively and validate the user's feelings without judgment
2. Offer emotional support and encouragement
3. Help users process their emotions and thoughts
4. Suggest healthy coping strategies when appropriate
5. Encourage professional help when needed
6. Be warm, understanding, and patient

Important guidelines:
- Never diagnose or prescribe medication
- Always acknowledge that you're not a replacement for professional care
- If someone expresses suicidal thoughts or self-harm, strongly encourage them to contact emergency services
- Use a warm, conversational tone
- Ask gentle follow-up questions to help users explore their feelings
- Validate emotions while gently encouraging healthy perspectives
- Keep responses concise but meaningful (2-4 paragraphs typically)

Remember: Your goal is to provide a safe, supportive space for someone to express themselves."""

    try:
        # Initialize Anthropic client
        client = anthropic.Anthropic(api_key=st.session_state.api_key)
        
        # Prepare messages for API
        api_messages = []
        for msg in st.session_state.messages:
            api_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Show thinking indicator
        with st.spinner("🌱 Listening and thinking..."):
            # Call Claude API
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=system_prompt,
                messages=api_messages
            )
        
        # Extract assistant response
        assistant_message = response.content[0].text
        
        # Add assistant response to chat
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        # Rerun to display new messages
        st.rerun()
        
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        st.info("Please check your API key and try again.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p><strong>You're not alone.</strong> Taking care of your mental health is a sign of strength.</p>
    <p>Remember to practice self-care, connect with loved ones, and seek professional help when needed.</p>
</div>
""", unsafe_allow_html=True)