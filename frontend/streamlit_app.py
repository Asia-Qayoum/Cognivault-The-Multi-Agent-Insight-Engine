"""
Modern Glassmorphic Streamlit Frontend for CogniVault
Beautiful, Tailwind-inspired interactive dashboard with glassmorphism effects
"""

import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Optional
import os
from datetime import datetime
from pathlib import Path

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="CogniVault - Multi-Agent Insight Engine",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
css_file = Path(__file__).parent / "style.css"
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# ==================== UTILITY FUNCTIONS ====================

def initialize_session_state():
    """Initialize session state variables."""
    defaults = {
        'session_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        'conversation_history': [],
        'uploaded_files': [],
        'stats': None,
        'selected_agents': ['research', 'summarization', 'critique'],
        'current_page': 'home'
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def upload_file(file, api_url: str):
    """Upload a file to the API."""
    try:
        files = {'file': (file.name, file.getvalue(), file.type)}
        response = requests.post(f"{api_url}/api/upload", files=files, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error uploading file: {str(e)}")
        return None


def upload_url(url: str, api_url: str):
    """Upload a URL to the API."""
    try:
        response = requests.post(
            f"{api_url}/api/upload-url",
            json={"url": url},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error uploading URL: {str(e)}")
        return None


def query_knowledge_base(query: str, session_id: str, agents: List[str], api_url: str):
    """Query the knowledge base using multi-agent system."""
    try:
        response = requests.post(
            f"{api_url}/api/query",
            json={
                "query": query,
                "session_id": session_id,
                "agents": agents
            },
            timeout=120
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error querying: {str(e)}")
        return None


def get_stats(api_url: str):
    """Get vector database statistics."""
    try:
        response = requests.get(f"{api_url}/api/stats", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.warning(f"Could not fetch stats: {str(e)}")
        return None


def format_confidence_score(score: float) -> tuple:
    """Format confidence score with color."""
    if score >= 0.7:
        return score, "high-confidence"
    elif score >= 0.4:
        return score, "medium-confidence"
    else:
        return score, "low-confidence"


def create_similarity_visualization(sources: List[Dict]):
    """Create modern visualization of source similarities."""
    if not sources:
        return None
    
    file_names = [s.get('file_name', 'Unknown')[:30] for s in sources]
    scores = [s.get('score', 0) for s in sources]
    
    fig = go.Figure(data=[
        go.Bar(
            x=file_names,
            y=scores,
            marker=dict(
                color=scores,
                colorscale='Viridis',
                showscale=True,
                line=dict(color='rgba(255, 255, 255, 0.3)', width=1)
            ),
            text=[f"{s:.3f}" for s in scores],
            textposition='auto',
            textfont=dict(color='white', size=12)
        )
    ])
    
    fig.update_layout(
        title={
            'text': "Source Relevance Scores",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'color': 'white', 'size': 18}
        },
        xaxis=dict(
            title={'text': 'Source', 'font': {'color': 'white'}},
            tickfont=dict(color='white'),
            gridcolor='rgba(255, 255, 255, 0.1)'
        ),
        yaxis=dict(
            title={'text': 'Relevance Score', 'font': {'color': 'white'}},
            tickfont=dict(color='white'),
            gridcolor='rgba(255, 255, 255, 0.1)'
        ),
        height=350,
        plot_bgcolor='rgba(0, 0, 0, 0)',
        paper_bgcolor='rgba(0, 0, 0, 0)',
        font=dict(color='white')
    )
    
    return fig


# ==================== UI COMPONENTS ====================

def render_top_nav():
    """Render modern top navigation bar."""
    st.markdown("""
        <div class="top-nav">
            <h1>
                <span class="logo-icon">🤖</span>
                CogniVault
            </h1>
            <div style="color: #64748b; font-size: 0.875rem; font-weight: 500;">
                Multi-Agent Intelligence System
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render modern sidebar with navigation and controls."""
    with st.sidebar:
        st.markdown("""
            <div style="padding: 1rem 0; border-bottom: 1px solid rgba(226, 232, 240, 0.8); margin-bottom: 1.5rem;">
                <h2 style="color: #0f172a; font-size: 1.25rem; margin: 0; font-weight: 600;">Navigation</h2>
            </div>
        """, unsafe_allow_html=True)
        
        # Navigation buttons
        nav_options = {
            "🏠 Home": "home",
            "💬 Chat": "chat",
            "📤 Upload": "upload", 
            "📈 Insights": "insights",
            "⚙️ Settings": "settings"
        }
        
        # Navigation buttons
        current_page = st.session_state.current_page
        
        for label, page_value in nav_options.items():
            is_active = current_page == page_value
            button_type = "primary" if is_active else "secondary"
            
            # Display button with appropriate styling
            if st.button(label, use_container_width=True, type=button_type, key=f"nav_{page_value}"):
                if st.session_state.current_page != page_value:
                    st.session_state.current_page = page_value
                    st.rerun()
        
        st.markdown("---")
        
        # Document Upload Section
        st.markdown("""
            <div style="margin-bottom: 1rem;">
                <h3 style="color: #0f172a; font-size: 1rem; font-weight: 600;">📚 Document Upload</h3>
            </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Upload Document",
            type=['pdf', 'txt', 'docx'],
            help="Upload PDF, TXT, or DOCX files",
            key="file_uploader"
        )
        
        if uploaded_file:
            if st.button("📤 Upload File", use_container_width=True, type="primary"):
                with st.spinner("Processing document..."):
                    result = upload_file(uploaded_file, API_BASE_URL)
                    if result:
                        st.success(f"✅ {result['message']}")
                        st.session_state.uploaded_files.append(uploaded_file.name)
                        st.session_state.stats = result.get('vector_db_stats')
        
        st.markdown("---")
        
        # URL Upload
        st.markdown("""
            <div style="margin-bottom: 0.5rem;">
                <h4 style="color: #475569; font-size: 0.9rem; font-weight: 500;">🌐 Upload from URL</h4>
            </div>
        """, unsafe_allow_html=True)
        
        url = st.text_input("Enter URL", placeholder="https://example.com/article", key="url_input")
        if st.button("📥 Upload URL", use_container_width=True):
            if url:
                with st.spinner("Processing URL..."):
                    result = upload_url(url, API_BASE_URL)
                    if result:
                        st.success(f"✅ {result['message']}")
                        st.session_state.stats = result.get('vector_db_stats')
        
        st.markdown("---")
        
        # Statistics
        st.markdown("""
            <div style="margin-bottom: 0.5rem;">
                <h4 style="color: #475569; font-size: 0.9rem; font-weight: 500;">📊 Knowledge Base Stats</h4>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔄 Refresh Stats", use_container_width=True):
            st.session_state.stats = get_stats(API_BASE_URL)
        
        if st.session_state.stats:
            stats = st.session_state.stats.get('vector_db', {})
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Documents", stats.get('total_vectors', 0))
            with col2:
                st.metric("DB Type", stats.get('type', 'N/A').upper())
        
        st.markdown("---")
        
        # Agent Configuration
        st.markdown("""
            <div style="margin-bottom: 0.5rem;">
                <h4 style="color: #475569; font-size: 0.9rem; font-weight: 500;">🤖 Agent Configuration</h4>
            </div>
        """, unsafe_allow_html=True)
        
        use_research = st.checkbox("🔍 Research Agent", value='research' in st.session_state.selected_agents)
        use_summarization = st.checkbox("📝 Summarization Agent", value='summarization' in st.session_state.selected_agents)
        use_critique = st.checkbox("🎯 Critique Agent", value='critique' in st.session_state.selected_agents)
        
        st.session_state.selected_agents = []
        if use_research:
            st.session_state.selected_agents.append('research')
        if use_summarization:
            st.session_state.selected_agents.append('summarization')
        if use_critique:
            st.session_state.selected_agents.append('critique')
        
        if not st.session_state.selected_agents:
            st.warning("⚠️ Select at least one agent")


def render_home_page():
    """Render the home/dashboard page."""
    st.markdown("""
        <div class="glass-container fade-in">
            <h2 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">Welcome to CogniVault</h2>
            <p style="color: #475569; line-height: 1.6; font-size: 1.05rem;">
                Upload documents, ask questions, and get intelligent responses powered by multiple AI agents.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Quick Stats Grid
    if st.session_state.stats:
        col1, col2, col3 = st.columns(3)
        stats = st.session_state.stats.get('vector_db', {})
        
        with col1:
            st.markdown(f"""
                <div class="glass-card">
                    <div style="color: #64748b; font-size: 0.875rem; margin-bottom: 0.5rem; font-weight: 500;">Total Documents</div>
                    <div style="color: #0f172a; font-size: 2rem; font-weight: 700;">{stats.get('total_vectors', 0)}</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="glass-card">
                    <div style="color: #64748b; font-size: 0.875rem; margin-bottom: 0.5rem; font-weight: 500;">Database Type</div>
                    <div style="color: #0f172a; font-size: 2rem; font-weight: 700;">{stats.get('type', 'N/A').upper()}</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div class="glass-card">
                    <div style="color: #64748b; font-size: 0.875rem; margin-bottom: 0.5rem; font-weight: 500;">Conversations</div>
                    <div style="color: #0f172a; font-size: 2rem; font-weight: 700;">{len(st.session_state.conversation_history)}</div>
                </div>
            """, unsafe_allow_html=True)
    
    # Recent Conversations
    if st.session_state.conversation_history:
        st.markdown("### Recent Conversations")
        for conv in list(reversed(st.session_state.conversation_history))[:3]:
            st.markdown(f"""
                <div class="message-bubble user slide-up">
                    <div style="color: #0f172a; font-weight: 600; margin-bottom: 0.5rem;">{conv['query'][:80]}...</div>
                    <div style="color: #64748b; font-size: 0.875rem;">{conv['timestamp'][:19]}</div>
                </div>
            """, unsafe_allow_html=True)


def render_chat_page():
    """Render the chat/query interface."""
    st.markdown("""
        <div class="glass-container">
            <h2 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">💬 Ask Questions About Your Documents</h2>
            <p style="color: #475569; font-size: 1.05rem;">Query your knowledge base using the multi-agent AI system</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Query Input
    query = st.text_area(
        "Enter your query",
        height=120,
        placeholder="Example: What are the main ethical concerns in quantum computing? Summarize key findings and identify bias.",
        help="Ask questions about uploaded documents",
        key="query_input"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        submit_query = st.button("🔍 Query", type="primary", use_container_width=True)
    
    if submit_query and query:
        if not st.session_state.selected_agents:
            st.error("Please select at least one agent in the sidebar")
        else:
            with st.spinner("🤖 Agents are thinking..."):
                result = query_knowledge_base(
                    query,
                    st.session_state.session_id,
                    st.session_state.selected_agents,
                    API_BASE_URL
                )
                
                if result:
                    # Confidence Score
                    confidence, confidence_class = format_confidence_score(
                        result.get('confidence_score', 0)
                    )
                    st.markdown(
                        f'<div class="confidence-score {confidence_class}">'
                        f'Confidence Score: {confidence:.2%}'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                    
                    # Agent Badges
                    agents_used = result.get('agents_used', [])
                    badges_html = ""
                    for agent in agents_used:
                        if agent == 'research':
                            badges_html += '<span class="agent-badge research-badge">🔍 Research</span>'
                        elif agent == 'summarization':
                            badges_html += '<span class="agent-badge summary-badge">📝 Summarization</span>'
                        elif agent == 'critique':
                            badges_html += '<span class="agent-badge critique-badge">🎯 Critique</span>'
                    
                    st.markdown(f'<div style="margin: 1rem 0;">{badges_html}</div>', unsafe_allow_html=True)
                    
                    # Response Message Bubble
                    response_text = result.get('response', '')
                    st.markdown(f"""
                        <div class="message-bubble assistant slide-up">
                            <h3 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">🤖 Multi-Agent Response</h3>
                            <div style="color: #475569; line-height: 1.8; white-space: pre-wrap; font-size: 1rem;">{response_text}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Sources
                    sources = result.get('sources', [])
                    if sources:
                        with st.expander("📚 View Sources", expanded=False):
                            for i, source in enumerate(sources[:5], 1):
                                st.markdown(f"""
                                    <div class="source-card slide-up">
                                        <div class="source-card-title">{i}. {source.get('file_name', 'Unknown')}</div>
                                        <div class="source-card-meta">
                                            <span>Relevance: {source.get('score', 0):.3f}</span>
                                            <span>Chunk: {source.get('chunk_index', 'N/A')}</span>
                                        </div>
                                        <div style="color: #64748b; font-size: 0.875rem; margin-top: 0.5rem; line-height: 1.6;">
                                            {source.get('text', '')[:200]}...
                                        </div>
                                    </div>
                                """, unsafe_allow_html=True)
                        
                        # Visualization
                        fig = create_similarity_visualization(sources)
                        if fig:
                            st.plotly_chart(fig, use_container_width=True, theme=None)
                    
                    # Add to conversation history
                    st.session_state.conversation_history.append({
                        'query': query,
                        'response': response_text,
                        'timestamp': datetime.now().isoformat(),
                        'confidence': confidence,
                        'agents': agents_used
                    })


def render_insights_page():
    """Render the analytics/insights page."""
    st.markdown("""
        <div class="glass-container">
            <h2 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">📈 Analytics Dashboard</h2>
            <p style="color: #475569; font-size: 1.05rem;">Visualize your query patterns and agent performance</p>
        </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.conversation_history:
        col1, col2 = st.columns(2)
        
        with col1:
            # Confidence Scores Over Time
            confidences = [c['confidence'] for c in st.session_state.conversation_history]
            timestamps = [c['timestamp'] for c in st.session_state.conversation_history]
            
            fig = px.line(
                x=timestamps,
                y=confidences,
                labels={'x': 'Time', 'y': 'Confidence Score'},
                title="Confidence Scores Over Time"
            )
            fig.update_layout(
                plot_bgcolor='rgba(0, 0, 0, 0)',
                paper_bgcolor='rgba(0, 0, 0, 0)',
                font=dict(color='white'),
                title_font=dict(color='white', size=18),
                xaxis=dict(gridcolor='rgba(255, 255, 255, 0.1)'),
                yaxis=dict(gridcolor='rgba(255, 255, 255, 0.1)')
            )
            st.plotly_chart(fig, use_container_width=True, theme=None)
        
        with col2:
            # Agent Usage Distribution
            agent_counts = {}
            for conv in st.session_state.conversation_history:
                for agent in conv['agents']:
                    agent_counts[agent] = agent_counts.get(agent, 0) + 1
            
            if agent_counts:
                fig = px.pie(
                    values=list(agent_counts.values()),
                    names=list(agent_counts.keys()),
                    title="Agent Usage Distribution"
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0, 0, 0, 0)',
                    paper_bgcolor='rgba(0, 0, 0, 0)',
                    font=dict(color='white'),
                    title_font=dict(color='white', size=18)
                )
                fig.update_traces(textfont=dict(color='white'))
                st.plotly_chart(fig, use_container_width=True, theme=None)
    else:
        st.info("No analytics data yet. Start querying to see statistics!")


def render_settings_page():
    """Render the settings page."""
    st.markdown("""
        <div class="glass-container">
            <h2 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">⚙️ Settings</h2>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### API Configuration")
    st.text_input("Backend API URL", value=API_BASE_URL, disabled=True, key="api_url_display")
    
    st.markdown("### Session Management")
    if st.button("🗑️ Clear Conversation History", use_container_width=True):
        st.session_state.conversation_history = []
        st.success("Conversation history cleared!")
        st.rerun()
    
    st.markdown("### About")
    st.markdown("""
        <div class="glass-card">
            <p style="color: #475569; line-height: 1.6; font-size: 1.05rem;">
                <strong style="color: #0f172a;">CogniVault: The Multi-Agent Insight Engine</strong><br>
                Powered by LangChain, Jina Embeddings, and OpenAI GPT models.
            </p>
        </div>
    """, unsafe_allow_html=True)


# ==================== MAIN APP ====================

def main():
    """Main Streamlit application."""
    initialize_session_state()
    
    # Render top navigation
    render_top_nav()
    
    # Render sidebar
    render_sidebar()
    
    # Render current page based on selection
    current_page = st.session_state.current_page
    
    if current_page == 'home':
        render_home_page()
        st.markdown("---")
        render_chat_page()
    elif current_page == 'chat':
        render_chat_page()
        # Show conversation history below chat
        if st.session_state.conversation_history:
            st.markdown("---")
            st.markdown("### 📖 Conversation History")
            for i, conv in enumerate(reversed(st.session_state.conversation_history)):
                with st.expander(
                    f"💭 {conv['query'][:60]}... | {conv['timestamp'][:19]}",
                    expanded=False
                ):
                    st.markdown(f"""
                        <div class="message-bubble user">
                            <strong style="color: #0f172a;">Query:</strong><br>
                            <div style="color: #475569; margin-top: 0.5rem;">{conv['query']}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"""
                        <div class="message-bubble assistant" style="margin-top: 1rem;">
                            <strong style="color: #0f172a;">Response:</strong><br>
                            <div style="color: #475569; margin-top: 0.5rem; white-space: pre-wrap;">{conv['response']}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"**Confidence:** {conv['confidence']:.2%}")
                    st.markdown(f"**Agents Used:** {', '.join(conv['agents'])}")
            
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.conversation_history = []
                st.rerun()
    elif current_page == 'upload':
        st.markdown("""
            <div class="glass-container">
                <h2 style="color: #0f172a; margin-bottom: 1rem; font-weight: 700;">📤 Upload Documents</h2>
                <p style="color: #475569; font-size: 1.05rem;">Use the sidebar to upload documents or URLs. Supported formats: PDF, TXT, DOCX</p>
            </div>
        """, unsafe_allow_html=True)
    elif current_page == 'insights':
        render_insights_page()
    elif current_page == 'settings':
        render_settings_page()
    else:
        # Default to chat
        render_chat_page()


if __name__ == "__main__":
    main()
