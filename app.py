"""
Car Recommendation App - Streamlit UI
Local LLM-powered conversational car recommendation system
"""

import streamlit as st
import json
import sys
import uuid
from datetime import datetime
from pathlib import Path

# Import backend components
from backend.llm_client import get_llm_client
from backend.recommender import RecommendationEngine, UserProfile
from backend.logger import logger
from backend.chat_history import ChatHistoryManager

# Suppress verbose logging
import logging
logging.getLogger('langchain').setLevel(logging.ERROR)
logging.getLogger('httpx').setLevel(logging.ERROR)


# Page configuration
st.set_page_config(
    page_title="Car Recommendation Engine",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    /* Main container styling */
    .main {
        padding: 2rem 3rem;
    }
    
    /* Header styling */
    .main h1 {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00D9FF 0%, #00A3CC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    
    /* Subtitle/caption styling */
    .main .element-container:has(p) p {
        font-size: 1rem;
        color: #8B92A8;
        margin-bottom: 2rem;
    }
    
    /* Chat input styling */
    .stChatInput {
        border-radius: 12px;
        border: 1px solid #2A2D3A;
        background: #1A1D29;
    }
    
    .stChatInput > div > div {
        background: #1A1D29;
    }
    
    /* Chat message styling */
    .stChatMessage {
        background: #1A1D29;
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        border: 1px solid #2A2D3A;
    }
    
    /* User message specific */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #1A3A52 0%, #1A2A42 100%);
        border-color: #00D9FF33;
    }
    
    /* Cards and containers */
    .element-container div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlock"] {
        background: #1A1D29;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #2A2D3A;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        border: 1px solid #2A2D3A;
        background: #1A1D29;
        color: #FAFAFA;
        font-weight: 500;
        padding: 0.5rem 1.5rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: #00D9FF;
        border-color: #00D9FF;
        color: #0E1117;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 217, 255, 0.3);
    }
    
    /* Link buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00D9FF 0%, #00A3CC 100%);
        border: none;
        color: #0E1117;
        font-weight: 600;
    }
    
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #00A3CC 0%, #007999 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0, 217, 255, 0.4);
    }
    
    /* Progress bars */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #00D9FF 0%, #00A3CC 100%);
        border-radius: 8px;
    }
    
    /* Metric styling */
    .stMetric {
        background: #1A1D29;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #2A2D3A;
    }
    
    .stMetric label {
        color: #8B92A8;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        font-size: 1.5rem;
        font-weight: 700;
        color: #00D9FF;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: #1A1D29;
        border-right: 1px solid #2A2D3A;
    }
    
    section[data-testid="stSidebar"] h1 {
        font-size: 1.5rem;
        color: #00D9FF;
        font-weight: 700;
        margin-bottom: 1.5rem;
    }
    
    /* Divider */
    hr {
        border-color: #2A2D3A;
        margin: 2rem 0;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: #1A1D29;
        border-radius: 8px;
        border: 1px solid #2A2D3A;
        font-weight: 500;
    }
    
    .streamlit-expanderHeader:hover {
        background: #232633;
        border-color: #00D9FF33;
    }
    
    /* Image styling */
    img {
        border-radius: 12px;
        border: 1px solid #2A2D3A;
    }
    
    /* Subheaders */
    .main h2 {
        font-size: 1.75rem;
        font-weight: 700;
        color: #FAFAFA;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    .main h3 {
        font-size: 1.25rem;
        font-weight: 600;
        color: #00D9FF;
        margin-bottom: 0.5rem;
    }
    
    /* Links */
    a {
        color: #00D9FF;
        text-decoration: none;
        transition: all 0.3s ease;
    }
    
    a:hover {
        color: #00A3CC;
        text-decoration: underline;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #00D9FF !important;
    }
    
    /* Custom loading animation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    @keyframes shimmer {
        0% { background-position: -1000px 0; }
        100% { background-position: 1000px 0; }
    }
    
    .loading-container {
        background: linear-gradient(
            90deg,
            #1A1D29 0%,
            #252842 50%,
            #1A1D29 100%
        );
        background-size: 1000px 100%;
        animation: shimmer 2s infinite;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
    }
    
    /* Info/warning boxes */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid #00D9FF;
        background: #1A1D29;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_components():
    """Initialize LLM and recommendation engine (cached)"""
    
    logger.log_info("Initializing app components...")
    
    # Check if database exists
    db_path = "data/cars.sqlite"
    if not Path(db_path).exists():
        st.error(f"❌ Database not found at {db_path}")
        st.info("Run `python scripts/ingest.py` first to create the database")
        st.stop()
    
    # Initialize LLM client
    logger.start_process("LLM Client Initialization")
    with st.spinner("🔧 Initializing AI model..."):
        try:
            llm_client = get_llm_client()
            logger.end_process(success=True, result=type(llm_client).__name__)
        except Exception as e:
            logger.log_error("LLM Init", str(e), severity="CRITICAL")
            st.error(f"❌ Failed to initialize LLM: {e}")
            st.info("Make sure Ollama is running: `ollama serve`")
            st.stop()
    
    # Initialize recommendation engine
    logger.start_process("Recommendation Engine Initialization", {"database": db_path})
    try:
        engine = RecommendationEngine(llm_client, db_path)
        logger.end_process(success=True, result="Engine ready")
    except Exception as e:
        logger.log_error("Engine Init", str(e), severity="CRITICAL")
        st.error(f"❌ Failed to initialize engine: {e}")
        st.stop()
    
    # Initialize chat history manager
    chat_history = ChatHistoryManager("data/chat_history")
    
    return engine, llm_client, chat_history


def init_session_state():
    """Initialize session state variables"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'profile' not in st.session_state:
        st.session_state.profile = UserProfile()
    
    if 'recommendations' not in st.session_state:
        st.session_state.recommendations = []
    
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    
    if 'conversation_id' not in st.session_state:
        st.session_state.conversation_id = str(uuid.uuid4())
    
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False


def display_chat_message(role: str, content: str):
    """Display a chat message"""
    with st.chat_message(role):
        st.markdown(content)


def display_car_card(car: dict, score: float, score_breakdown: dict, explanation: str):
    """Display a car recommendation card with modern design"""
    # Container with modern card styling
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1A1D29 0%, #1F2230 100%); 
                border-radius: 16px; 
                padding: 2rem; 
                margin-bottom: 2rem;
                border: 1px solid #2A2D3A;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 3], gap="large")
    
    with col1:
        # Display first image if available
        try:
            images = json.loads(car['image_urls'].replace("'", '"'))
            if images and len(images) > 0:
                st.markdown("""
                <div style="border-radius: 12px; overflow: hidden; border: 1px solid #2A2D3A;">
                """, unsafe_allow_html=True)
                st.image(images[0], use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
        except:
            st.markdown("""
            <div style="background: #232633; 
                        border-radius: 12px; 
                        padding: 3rem; 
                        text-align: center;
                        border: 1px dashed #2A2D3A;">
                <p style="color: #6B7280; font-size: 2rem; margin: 0;">📷</p>
                <p style="color: #8B92A8; margin: 0.5rem 0 0 0;">No image available</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        # Car title
        st.markdown(f"""
        <h3 style="font-size: 1.75rem; font-weight: 700; color: #FAFAFA; margin-bottom: 1rem;">
            {car['year']} {car['make']} {car['model']}
        </h3>
        """, unsafe_allow_html=True)
        
        # Price badge
        st.markdown(f"""
        <div style="display: inline-block; 
                    background: linear-gradient(135deg, #00D9FF 0%, #00A3CC 100%);
                    padding: 0.5rem 1.25rem;
                    border-radius: 8px;
                    margin-bottom: 1.5rem;">
            <span style="color: #0E1117; font-weight: 700; font-size: 1.25rem;">
                {car['price']:,.0f} PKR
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        # Specs grid
        spec_col1, spec_col2 = st.columns(2)
        with spec_col1:
            st.markdown(f"""
            <div style="margin-bottom: 0.75rem;">
                <span style="color: #6B7280; font-size: 0.875rem;">📏 Mileage</span><br>
                <span style="color: #FAFAFA; font-weight: 600;">{car['kms_driven']:,} km</span>
            </div>
            <div style="margin-bottom: 0.75rem;">
                <span style="color: #6B7280; font-size: 0.875rem;">⛽ Fuel Type</span><br>
                <span style="color: #FAFAFA; font-weight: 600;">{car['fuel_type']}</span>
            </div>
            """, unsafe_allow_html=True)
        
        with spec_col2:
            st.markdown(f"""
            <div style="margin-bottom: 0.75rem;">
                <span style="color: #6B7280; font-size: 0.875rem;">⚙️ Transmission</span><br>
                <span style="color: #FAFAFA; font-weight: 600;">{car['transmission']}</span>
            </div>
            <div style="margin-bottom: 0.75rem;">
                <span style="color: #6B7280; font-size: 0.875rem;">📍 Location</span><br>
                <span style="color: #FAFAFA; font-weight: 600;">{car['seller_location']}</span>
            </div>
            """, unsafe_allow_html=True)
        
        # Match score with modern progress bar
        st.markdown("<div style='margin-top: 1.5rem; margin-bottom: 1rem;'>", unsafe_allow_html=True)
        st.markdown(f"<span style='color: #8B92A8; font-size: 0.875rem;'>Match Score</span>", unsafe_allow_html=True)
        st.progress(score)
        st.markdown(f"<span style='color: #00D9FF; font-weight: 700; font-size: 1.125rem;'>{score:.1%} Match</span>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Score breakdown in expander
        with st.expander("📊 Detailed Score Breakdown"):
            for key, value in score_breakdown.items():
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.caption(key.replace('_', ' ').title())
                with col_b:
                    st.caption(f"{value:.2f}")
    
    # Explanation section
    st.markdown("""
    <div style="margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid #2A2D3A;">
        <h4 style="color: #00D9FF; font-size: 1.125rem; font-weight: 600; margin-bottom: 0.75rem;">💡 Why this car?</h4>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"<div style='color: #C9D1D9; line-height: 1.6;'>{explanation}</div>", unsafe_allow_html=True)
    
    # Link to listing
    if car.get('profile_url'):
        st.markdown("<div style='margin-top: 1.5rem;'>", unsafe_allow_html=True)
        st.link_button("🔗 View Original Listing", car['profile_url'], use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)


def display_profile_sidebar(profile: UserProfile, chat_history: ChatHistoryManager):
    """Display current profile and chat history in sidebar"""
    
    # Conversation management section
    st.sidebar.markdown("""
    <div style="padding: 1rem 0; border-bottom: 1px solid #2A2D3A; margin-bottom: 1.5rem;">
        <h2 style="font-size: 1.25rem; font-weight: 700; color: #00D9FF; margin: 0 0 1rem 0;">💬 Conversations</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if st.sidebar.button("➕ New Chat", use_container_width=True):
        # Save current conversation before starting new one
        if st.session_state.messages:
            chat_history.save_conversation(
                st.session_state.conversation_id,
                st.session_state.messages,
                st.session_state.profile.to_dict()
            )
        
        # Start new conversation
        st.session_state.conversation_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.profile = UserProfile()
        st.session_state.recommendations = []
        st.rerun()
    
    if st.sidebar.button("📂 History", use_container_width=True):
        st.session_state.show_history = not st.session_state.show_history
        st.rerun()
    
    if st.sidebar.button("💾 Save", use_container_width=True):
        if st.session_state.messages:
            chat_history.save_conversation(
                st.session_state.conversation_id,
                st.session_state.messages,
                st.session_state.profile.to_dict()
            )
            st.toast("✅ Conversation saved!", icon="✅")
        else:
            st.toast("No messages to save", icon="ℹ️")
    
    # Show conversation history if toggle is on
    if st.session_state.show_history:
        st.sidebar.markdown("""
        <div style="padding: 1rem 0; border-top: 1px solid #2A2D3A; margin-top: 1.5rem;">
            <h3 style="font-size: 1rem; font-weight: 600; color: #FAFAFA; margin: 0 0 1rem 0;">📜 Saved Conversations</h3>
        </div>
        """, unsafe_allow_html=True)
        
        conversations = chat_history.list_conversations()
        
        if conversations:
            for conv in conversations:
                col_title, col_del = st.sidebar.columns([4, 1], gap="small")
                
                with col_title:
                    # Load conversation on click
                    if st.button(
                        f"📌 {conv['title'][:40]}{'...' if len(conv['title']) > 40 else ''}",
                        key=f"load_{conv['id']}",
                        use_container_width=True
                    ):
                        # Save current conversation
                        if st.session_state.messages:
                            chat_history.save_conversation(
                                st.session_state.conversation_id,
                                st.session_state.messages,
                                st.session_state.profile.to_dict()
                            )
                        
                        # Load selected conversation
                        loaded = chat_history.load_conversation(conv['id'])
                        if loaded:
                            st.session_state.conversation_id = loaded['id']
                            st.session_state.messages = loaded['messages']
                            st.session_state.profile = UserProfile.from_dict(loaded['profile'])
                            st.session_state.recommendations = []
                            st.rerun()
                
                with col_del:
                    if st.button("🗑️", key=f"del_{conv['id']}", use_container_width=True):
                        chat_history.delete_conversation(conv['id'])
                        st.sidebar.success("Deleted!")
                        st.rerun()
                
                # Show conversation metadata
                st.sidebar.caption(f"📝 {conv['message_count']} messages")
        else:
            st.sidebar.info("No saved conversations yet")
    
    # Preferences section
    st.sidebar.markdown("""
    <div style="padding: 1rem 0; border-top: 1px solid #2A2D3A; margin-top: 2rem; border-bottom: 1px solid #2A2D3A; margin-bottom: 1.5rem;">
        <h2 style="font-size: 1.5rem; font-weight: 700; color: #00D9FF; margin: 0;">🎯 Your Preferences</h2>
    </div>
    """, unsafe_allow_html=True)
    
    profile_dict = profile.to_dict()
    
    # Budget
    if profile.budget_max:
        st.sidebar.metric("Budget", f"{profile.budget_max:,.0f} PKR")
    else:
        st.sidebar.caption("Budget: Not specified")
    
    # Other preferences
    preferences = []
    if profile.fuel_preference:
        preferences.append(f"⛽ {profile.fuel_preference}")
    if profile.transmission:
        preferences.append(f"⚙️ {profile.transmission}")
    if profile.use_case:
        preferences.append(f"🎯 {profile.use_case}")
    if profile.seats:
        preferences.append(f"👥 {profile.seats} seater")
    if profile.brand_pref:
        preferences.append(f"🏷️ {', '.join(profile.brand_pref)}")
    
    if preferences:
        for pref in preferences:
            st.sidebar.markdown(f"- {pref}")
    else:
        st.sidebar.caption("Tell me about your preferences!")
    
    # Reset button
    if st.sidebar.button("🔄 Reset Preferences"):
        st.session_state.profile = UserProfile()
        st.session_state.messages = []
        st.session_state.recommendations = []
        st.rerun()


def main():
    """Main app function"""
    
    # Initialize
    init_session_state()
    engine, llm_client, chat_history = init_components()
    
    # Title with modern styling
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="margin-bottom: 0.5rem; font-size: 2.5rem; font-weight: 700;">Your Personal Offline Car Advisor</h1>
        <p style="color: #8B92A8; font-size: 1rem; margin: 0;">Find your perfect car with AI-powered recommendations</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar with profile and chat history
    display_profile_sidebar(st.session_state.profile, chat_history)
    
    # Quick action buttons for first-time users
    if len(st.session_state.messages) == 0:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1A1D29 0%, #1F2230 100%);
                    border-radius: 12px;
                    padding: 1.5rem;
                    margin-bottom: 2rem;
                    border: 1px solid #2A2D3A;">
            <p style="color: #00D9FF; font-weight: 600; font-size: 1.125rem; margin-bottom: 1rem;">💡 Quick Start Examples:</p>
            <div style="display: grid; gap: 0.5rem;">
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🚗 Family car under 2M", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": "I need a family car under 2 million"})
                st.rerun()
            if st.button("⛽ Fuel efficient city car", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": "Show me fuel efficient cars for city driving"})
                st.rerun()
        
        with col2:
            if st.button("🛣️ Highway cruiser under 3M", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": "I want a car for highway travel under 3 million"})
                st.rerun()
            if st.button("🏙️ Compact automatic", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": "Find me a compact automatic car"})
                st.rerun()
        
        st.markdown("</div></div>", unsafe_allow_html=True)
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(message['role'], message['content'])
    
    # Chat input with helpful placeholder
    if prompt := st.chat_input("💡 e.g., 'Show me family cars under 2 million with good fuel economy'"):
        # Log user request
        logger.log_request(prompt)
        
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_chat_message("user", prompt)
        
        # Update profile with loading indicator
        with st.spinner("🧠 Understanding your preferences..."):
            logger.start_process("Profile Update", {"message_length": len(prompt)})
            st.session_state.profile = engine.update_profile(
                prompt,
                st.session_state.profile
            )
            logger.end_process(success=True, result="Profile updated")
        
        # Check if user wants recommendations
        wants_recommendations = any(
            keyword in prompt.lower()
            for keyword in ['recommend', 'show', 'find', 'search', 'suggest', 'what cars']
        )
        
        logger.log_process_step("User Intent", "Recommendations" if wants_recommendations else "Conversation")
        
        # Generate response with detailed loading states
        # If user wants recommendations, get them
        if wants_recommendations:
            # Show loading animation
            loading_placeholder = st.empty()
            loading_placeholder.markdown("""
            <div class="loading-container">
                <p style="color: #00D9FF; font-size: 1.25rem; font-weight: 600; margin: 0;">
                    🔍 Searching database...
                </p>
                <p style="color: #8B92A8; font-size: 0.875rem; margin-top: 0.5rem;">
                    Finding the perfect cars for you
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            logger.start_process("Car Recommendation Search", {"top_k": 3})
            recommendations = engine.get_recommendations(
                st.session_state.profile,
                top_k=3
            )
            logger.end_process(success=True, result=f"Found {len(recommendations)} cars")
            loading_placeholder.empty()
            
            if recommendations:
                response = "Based on your preferences, here are my top 3 recommendations:\n\n"
                st.session_state.recommendations = recommendations
            else:
                response = (
                    "I couldn't find any cars matching your exact preferences. "
                    "Try adjusting your budget or requirements."
                )
        else:
            # Quick directive response based on missing profile info
            logger.start_process("Quick Response Generation")
            profile_dict = st.session_state.profile.to_dict()
            
            # Try LLM-generated dynamic response first
            logger.start_process("Generating Dynamic Response")
            llm_response = engine.generate_dynamic_response(
                st.session_state.profile,
                prompt
            )
            logger.end_process(success=True, result="Dynamic response generated" if llm_response else "Using fallback")
            
            if llm_response:
                response = llm_response
            else:
                # Fallback to hardcoded if LLM fails
                missing = []
                if not profile_dict.get('budget_max'):
                    missing.append("💰 **budget** (e.g., 'under 2 million PKR')")
                if not profile_dict.get('use_case'):
                    missing.append("🎯 **intended use** (e.g., 'family car', 'daily commute', 'highway travel')")
                if not profile_dict.get('fuel_preference'):
                    missing.append("⛽ **fuel preference** (e.g., 'petrol', 'diesel', 'hybrid')")
                
                if missing:
                    response = f"Got it! To find your perfect car, I need a few more details:\n\n" + "\n".join([f"- {item}" for item in missing[:2]])
                    response += "\n\n💡 **Quick tip**: Just say something like *'Show me petrol cars under 2 million for family use'* to get instant recommendations!"
                else:
                    response = "Perfect! I have your preferences. Ready to see recommendations? Just type **'show me cars'** or **'find recommendations'**!"
        
        # Add assistant response
        st.session_state.messages.append({"role": "assistant", "content": response})
        display_chat_message("assistant", response)
        
        # Display recommendations if available
        if st.session_state.recommendations:
            st.markdown("""
            <div style="margin: 3rem 0 2rem 0; padding: 2rem 0; border-top: 2px solid #2A2D3A;">
                <h2 style="font-size: 2rem; font-weight: 700; color: #FAFAFA; margin-bottom: 0.5rem;">🎯 Top Recommendations</h2>
                <p style="color: #8B92A8; margin: 0;">Personalized picks based on your preferences</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Show generating status
            status_placeholder = st.empty()
            status_placeholder.markdown("""
            <div class="loading-container">
                <p style="color: #00D9FF; font-size: 1.25rem; font-weight: 600; margin: 0;">
                    ✨ Generating personalized insights...
                </p>
                <p style="color: #8B92A8; font-size: 0.875rem; margin-top: 0.5rem;">
                    Analyzing each car for you
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            logger.start_process("Generating Explanations", {"cars": len(st.session_state.recommendations)})
            for idx, (car, score, breakdown) in enumerate(st.session_state.recommendations, 1):
                status_placeholder.markdown(f"""
                <div class="loading-container">
                    <p style="color: #00D9FF; font-size: 1.25rem; font-weight: 600; margin: 0;">
                        ✨ Analyzing Car {idx} of {len(st.session_state.recommendations)}
                    </p>
                    <p style="color: #8B92A8; font-size: 0.875rem; margin-top: 0.5rem;">
                        {car['year']} {car['make']} {car['model']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                logger.log_process_step(f"Explanation {idx}/{len(st.session_state.recommendations)}", f"{car['year']} {car['make']}")
                try:
                    explanation = engine.generate_explanation(
                        car,
                        st.session_state.profile,
                        breakdown
                    )
                except Exception as e:
                    logger.log_timeout(f"Explanation {idx}", 90)
                    # Fallback if explanation generation fails
                    explanation = f"**{car['year']} {car['make']} {car['model']}** - {car['price']:,.0f} PKR\n\nThis car matches your preferences."
                
                display_car_card(car, score, breakdown, explanation)
            
            status_placeholder.empty()
            logger.end_process(success=True, result="All explanations generated")
        
        # Auto-save conversation
        chat_history.save_conversation(
            st.session_state.conversation_id,
            st.session_state.messages,
            st.session_state.profile.to_dict()
        )
        
        # Note: Removed st.rerun() - it was clearing displayed recommendations
        # The app will naturally update with Streamlit's reactive model
    
    # Query history expander
    if st.session_state.messages:
        with st.expander("📜 Conversation History"):
            st.json({
                "messages": len(st.session_state.messages),
                "profile": st.session_state.profile.to_dict()
            })
    
    # Footer with modern styling
    st.markdown("""
    <div style="margin-top: 4rem; padding-top: 2rem; border-top: 1px solid #2A2D3A; text-align: center;">
        <p style="color: #6B7280; font-size: 0.875rem; line-height: 1.6;">
            ⚠️ This is a recommendation tool. Always verify details with the seller.<br>
            Prices and availability may have changed since listing.
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
