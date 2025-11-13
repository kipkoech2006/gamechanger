import streamlit as st
import anthropic
from datetime import datetime, timedelta
import pandas as pd
import time
import json

# Page configuration
st.set_page_config(
    page_title="MindfulChat - Mental Health Support",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        border-radius: 0.3rem;
        margin-bottom: 1rem;
    }
    .crisis-box {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 1rem;
        border-radius: 0.3rem;
        margin-bottom: 1rem;
    }
    .breathing-circle {
        width: 200px;
        height: 200px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        margin: 2rem auto;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 2rem;
        font-weight: bold;
    }
    .journal-entry {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant",
        "content": "Hello! I'm MindfulChat, your supportive companion. I'm here to listen without judgment and offer coping strategies. How are you feeling today?"
    })

if 'mood_log' not in st.session_state:
    st.session_state.mood_log = []

if 'journal_entries' not in st.session_state:
    st.session_state.journal_entries = []

if 'show_crisis_banner' not in st.session_state:
    st.session_state.show_crisis_banner = False

if 'breathing_active' not in st.session_state:
    st.session_state.breathing_active = False

# Crisis keywords
CRISIS_KEYWORDS = ['suicide', 'kill myself', 'end my life', 'want to die', 
                   'self harm', 'hurt myself', 'no reason to live', 'ending it']

def detect_crisis(text):
    """Detect crisis keywords in user message"""
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in CRISIS_KEYWORDS)

def get_bot_response(user_message, api_key):
    """Get response from Claude API"""
    try:
        client = anthropic.Anthropic(api_key=api_key)
        
        # Build conversation history
        conversation = []
        for msg in st.session_state.messages[:-1]:
            conversation.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        conversation.append({
            "role": "user",
            "content": user_message
        })
        
        system_prompt = """You are a compassionate mental health support chatbot. Your role is to:

1. Listen empathetically and validate feelings
2. Provide evidence-based coping strategies (breathing exercises, grounding techniques, CBT principles)
3. Encourage professional help when appropriate
4. NEVER diagnose or prescribe treatment
5. If someone mentions suicide, self-harm, or crisis: immediately acknowledge the seriousness, express care, and strongly encourage them to contact crisis services
6. Be warm, non-judgmental, and supportive
7. Use simple, clear language
8. Ask follow-up questions to understand better
9. Offer practical, actionable advice

Keep responses concise (2-4 paragraphs) and conversational."""

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=system_prompt,
            messages=conversation
        )
        
        return response.content[0].text
    
    except Exception as e:
        return f"I apologize, but I encountered an error: {str(e)}. Please try again or contact a mental health professional if you need immediate support."

def create_mood_chart():
    """Create mood visualization chart"""
    if not st.session_state.mood_log:
        return None
    
    df = pd.DataFrame(st.session_state.mood_log)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Convert mood to numeric for plotting
    mood_values = {
        'happy': 5,
        'neutral': 3,
        'tired': 2,
        'sad': 1,
        'anxious': 1,
        'angry': 1
    }
    df['mood_value'] = df['mood'].map(mood_values)
    
    return df

# Sidebar
with st.sidebar:
    st.title("🌱 MindfulChat")
    st.markdown("---")
    
    # API Key input
    api_key = st.text_input("Enter your Anthropic API Key:", type="password", 
                            help="Get your API key from https://console.anthropic.com/")
    
    st.markdown("---")
    
    # Navigation
    page = st.radio("Navigation", ["💬 Chat", "📊 Mood Tracker", "🧘 Breathing Exercise", "📝 Journal"])
    
    st.markdown("---")
    
    # Resources
    st.subheader("📚 Helpful Resources")
    st.markdown("""
    - [Mental Health Kenya](https://www.mentalhealthkenya.org/)
    - [WHO Mental Health](https://www.who.int/health-topics/mental-health)
    - [Mindfulness Exercises](https://www.mindful.org/)
    """)
    
    st.markdown("---")
    
    # Stats
    st.subheader("📈 Your Stats")
    st.metric("Chat Messages", len(st.session_state.messages))
    st.metric("Mood Check-ins", len(st.session_state.mood_log))
    st.metric("Journal Entries", len(st.session_state.journal_entries))

# CHAT PAGE
if page == "💬 Chat":
    st.title("🌸 MindfulChat")
    st.caption("Your compassionate mental health support companion")
    
    # Disclaimer
    st.markdown("""
    <div class="warning-box">
        <strong>⚠️ Important:</strong> This chatbot provides emotional support and coping strategies but is NOT a replacement for professional mental health care. If you're in crisis, please contact emergency services or a crisis hotline immediately.
    </div>
    """, unsafe_allow_html=True)
    
    # Crisis banner
    if st.session_state.show_crisis_banner:
        st.markdown("""
        <div class="crisis-box">
            <h3>🆘 Crisis Resources</h3>
            <p><strong>If you're in immediate danger, call emergency services (911/999)</strong></p>
            <p><strong>Kenya Crisis Hotlines:</strong></p>
            <ul>
                <li>🇰🇪 Kenya Red Cross: 1199</li>
                <li>🇰🇪 Befrienders Kenya: +254 722 178 177</li>
                <li>🇰🇪 Psychiatric Unit, KNH: +254 20 272 6300</li>
                <li>🌍 International: <a href="https://befrienders.org" target="_blank">Befrienders Worldwide</a></li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Display chat messages
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
    
    # Quick action buttons
    st.markdown("### Quick Actions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("😰 Feeling anxious"):
            user_message = "I'm feeling anxious"
            st.session_state.messages.append({"role": "user", "content": user_message})
            
            if api_key:
                with st.spinner("Thinking..."):
                    response = get_bot_response(user_message, api_key)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
    
    with col2:
        if st.button("😔 Feeling sad"):
            user_message = "I'm feeling sad"
            st.session_state.messages.append({"role": "user", "content": user_message})
            
            if api_key:
                with st.spinner("Thinking..."):
                    response = get_bot_response(user_message, api_key)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
    
    with col3:
        if st.button("🧘 Coping tips"):
            user_message = "I need some coping strategies"
            st.session_state.messages.append({"role": "user", "content": user_message})
            
            if api_key:
                with st.spinner("Thinking..."):
                    response = get_bot_response(user_message, api_key)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
    
    with col4:
        if st.button("💬 Talk about day"):
            user_message = "I want to talk about my day"
            st.session_state.messages.append({"role": "user", "content": user_message})
            
            if api_key:
                with st.spinner("Thinking..."):
                    response = get_bot_response(user_message, api_key)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        if not api_key:
            st.error("Please enter your Anthropic API key in the sidebar to continue.")
        else:
            if detect_crisis(prompt):
                st.session_state.show_crisis_banner = True
            
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.spinner("Thinking..."):
                response = get_bot_response(prompt, api_key)
                st.session_state.messages.append({"role": "assistant", "content": response})
            
            st.rerun()
    
    # Clear chat button
    if st.button("🔄 Clear Chat History"):
        st.session_state.messages = [st.session_state.messages[0]]
        st.session_state.show_crisis_banner = False
        st.rerun()

# MOOD TRACKER PAGE
elif page == "📊 Mood Tracker":
    st.title("📊 Mood Tracker")
    st.caption("Track and visualize your emotional well-being over time")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Log Your Mood")
        
        mood_options = {
            "😊 Happy": "happy",
            "😔 Sad": "sad",
            "😰 Anxious": "anxious",
            "😤 Angry": "angry",
            "😐 Neutral": "neutral",
            "😴 Tired": "tired"
        }
        
        selected_mood = st.selectbox("How are you feeling?", list(mood_options.keys()))
        
        # Optional note
        mood_note = st.text_area("Add a note (optional):", placeholder="What's contributing to this feeling?")
        
        if st.button("Log Mood", type="primary"):
            st.session_state.mood_log.append({
                "mood": mood_options[selected_mood],
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "note": mood_note
            })
            st.success(f"Mood logged: {selected_mood}")
            st.rerun()
        
        st.markdown("---")
        
        # Recent mood entries
        st.subheader("Recent Check-ins")
        if st.session_state.mood_log:
            for entry in reversed(st.session_state.mood_log[-5:]):
                mood_emoji = {
                    'happy': '😊',
                    'sad': '😔',
                    'anxious': '😰',
                    'angry': '😤',
                    'neutral': '😐',
                    'tired': '😴'
                }
                st.text(f"{mood_emoji.get(entry['mood'], '😐')} {entry['timestamp']}")
                if entry.get('note'):
                    st.caption(f"   Note: {entry['note']}")
        else:
            st.info("No mood logs yet. Start tracking!")
    
    with col2:
        st.subheader("Mood Trends")
        
        if st.session_state.mood_log:
            df = create_mood_chart()
            
            # Line chart
            st.line_chart(df.set_index('timestamp')['mood_value'])
            
            # Mood distribution
            st.subheader("Mood Distribution")
            mood_counts = df['mood'].value_counts()
            st.bar_chart(mood_counts)
            
            # Insights
            st.subheader("📈 Insights")
            most_common = mood_counts.idxmax()
            total_logs = len(st.session_state.mood_log)
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Total Check-ins", total_logs)
            with col_b:
                st.metric("Most Common Mood", most_common.title())
            with col_c:
                recent_avg = df.tail(7)['mood_value'].mean()
                st.metric("7-Day Avg", f"{recent_avg:.1f}/5")
            
            # Download data
            st.markdown("---")
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Mood Data",
                data=csv,
                file_name=f"mood_log_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.info("Start logging your mood to see trends and insights!")

# BREATHING EXERCISE PAGE
elif page == "🧘 Breathing Exercise":
    st.title("🧘 Breathing Exercise")
    st.caption("Guided breathing exercises to help calm your mind")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Choose Your Exercise")
        
        exercise_type = st.radio(
            "Select breathing technique:",
            ["4-7-8 Breathing", "Box Breathing", "Deep Breathing"]
        )
        
        # Exercise descriptions
        if exercise_type == "4-7-8 Breathing":
            st.info("""
            **4-7-8 Breathing** helps reduce anxiety and promote relaxation.
            - Breathe in for 4 seconds
            - Hold for 7 seconds
            - Breathe out for 8 seconds
            """)
            cycles = [(4, "Breathe In"), (7, "Hold"), (8, "Breathe Out")]
            
        elif exercise_type == "Box Breathing":
            st.info("""
            **Box Breathing** improves focus and reduces stress.
            - Breathe in for 4 seconds
            - Hold for 4 seconds
            - Breathe out for 4 seconds
            - Hold for 4 seconds
            """)
            cycles = [(4, "Breathe In"), (4, "Hold"), (4, "Breathe Out"), (4, "Hold")]
            
        else:
            st.info("""
            **Deep Breathing** promotes relaxation and oxygen flow.
            - Breathe in deeply for 5 seconds
            - Breathe out slowly for 5 seconds
            """)
            cycles = [(5, "Breathe In"), (5, "Breathe Out")]
        
        # Number of repetitions
        repetitions = st.slider("Number of cycles:", 1, 10, 3)
        
        # Start button
        if st.button("▶️ Start Exercise", type="primary"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            countdown_text = st.empty()
            
            total_cycles = repetitions * len(cycles)
            current_cycle = 0
            
            for rep in range(repetitions):
                st.write(f"### Cycle {rep + 1} of {repetitions}")
                
                for duration, instruction in cycles:
                    status_text.markdown(f"## {instruction}")
                    
                    for second in range(duration, 0, -1):
                        countdown_text.markdown(f"# {second}")
                        time.sleep(1)
                    
                    current_cycle += 1
                    progress_bar.progress(current_cycle / total_cycles)
            
            status_text.markdown("## ✅ Exercise Complete!")
            countdown_text.markdown("Great job! How do you feel?")
            st.balloons()
    
    with col2:
        st.subheader("💡 Tips")
        st.markdown("""
        - Find a quiet, comfortable space
        - Sit or lie down in a relaxed position
        - Close your eyes if comfortable
        - Focus on your breath
        - Don't force your breathing
        - Practice regularly for best results
        """)
        
        st.markdown("---")
        
        st.subheader("📚 Benefits")
        st.markdown("""
        - Reduces stress and anxiety
        - Lowers blood pressure
        - Improves focus
        - Promotes better sleep
        - Calms the nervous system
        """)

# JOURNAL PAGE
elif page == "📝 Journal":
    st.title("📝 Personal Journal")
    st.caption("Express your thoughts and feelings in a safe space")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("✍️ Write New Entry")
        
        # Journaling prompts
        prompts = [
            "What am I grateful for today?",
            "What emotions am I feeling right now?",
            "What challenged me today?",
            "What made me smile today?",
            "What do I need to let go of?",
            "What are my goals for tomorrow?",
            "How did I take care of myself today?",
            "What did I learn about myself?",
            "Custom (write freely)"
        ]
        
        selected_prompt = st.selectbox("Choose a prompt:", prompts)
        
        if selected_prompt != "Custom (write freely)":
            st.info(f"💭 {selected_prompt}")
        
        # Journal entry
        entry_text = st.text_area(
            "Your journal entry:",
            height=300,
            placeholder="Write your thoughts here..."
        )
        
        # Tags
        tags = st.multiselect(
            "Add tags (optional):",
            ["Gratitude", "Anxiety", "Joy", "Sadness", "Stress", "Achievement", "Reflection", "Goals"]
        )
        
        if st.button("💾 Save Entry", type="primary"):
            if entry_text.strip():
                st.session_state.journal_entries.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "prompt": selected_prompt,
                    "entry": entry_text,
                    "tags": tags
                })
                st.success("Journal entry saved!")
                st.rerun()
            else:
                st.warning("Please write something before saving.")
    
    with col2:
        st.subheader("📖 Previous Entries")
        
        if st.session_state.journal_entries:
            # Filter by date range
            date_filter = st.date_input(
                "Filter by date:",
                value=datetime.now().date(),
                max_value=datetime.now().date()
            )
            
            # Display entries
            for idx, entry in enumerate(reversed(st.session_state.journal_entries)):
                entry_date = datetime.strptime(entry['timestamp'], "%Y-%m-%d %H:%M:%S").date()
                
                if entry_date == date_filter:
                    with st.expander(f"📅 {entry['timestamp']} - {entry['prompt'][:30]}..."):
                        st.markdown(f"**Prompt:** {entry['prompt']}")
                        st.markdown(f"**Entry:**\n\n{entry['entry']}")
                        if entry['tags']:
                            st.markdown(f"**Tags:** {', '.join(entry['tags'])}")
            
            st.markdown("---")
            
            # Export journal
            journal_json = json.dumps(st.session_state.journal_entries, indent=2)
            st.download_button(
                label="📥 Export All Entries (JSON)",
                data=journal_json,
                file_name=f"journal_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
        else:
            st.info("No journal entries yet. Start writing!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: white; padding: 1rem;'>
    <p>Built with ❤️ for SDG 3: Good Health and Well-being</p>
    <p style='font-size: 0.8rem;'>Remember: It's okay to not be okay. Seeking help is a sign of strength.</p>
</div>
""", unsafe_allow_html=True)
