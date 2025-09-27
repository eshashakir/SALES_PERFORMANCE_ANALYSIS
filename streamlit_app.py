"""
Streamlit Frontend for Sales Performance Analysis API
"""

import json
import time
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

# Configure page
st.set_page_config(
    page_title="Sales Performance Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #ff7f0e;
        --success-color: #2ca02c;
        --warning-color: #d62728;
        --info-color: #17a2b8;
        --light-bg: #f8f9fa;
        --dark-bg: #343a40;
    }
    
    /* Custom header styling */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.9);
        text-align: center;
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
    }
    
    /* Metric cards styling */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid var(--primary-color);
        margin-bottom: 1rem;
        transition: transform 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Success/Error message styling */
    .success-message {
        background: linear-gradient(90deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .error-message {
        background: linear-gradient(90deg, #f8d7da 0%, #f5c6cb 100%);
        border: 1px solid #f5c6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background: white;
        border-radius: 8px;
        border: 2px solid #e9ecef;
    }
    
    /* Expander styling */
    .streamlit-expander {
        border: 1px solid #e9ecef;
        border-radius: 8px;
        background: #f8f9fa;
    }
    
    /* Footer styling */
    .footer {
        background: linear-gradient(90deg, #343a40 0%, #495057 100%);
        color: white;
        padding: 1rem;
        text-align: center;
        border-radius: 8px;
        margin-top: 2rem;
    }
    
    /* Loading spinner styling */
    .stSpinner {
        color: var(--primary-color);
    }
    
    /* Custom metric styling */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2rem;
        }
        .metric-card {
            padding: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def make_api_request(endpoint, params=None):
    """Make API request with error handling"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.get(url, params=params, timeout=30)
        if response.status_code == 200:
            return response.json(), None
        else:
            return None, f"API Error {response.status_code}: {response.text}"
    except requests.exceptions.ConnectionError:
        return None, "❌ Cannot connect to API. Make sure the server is running on localhost:8000"
    except requests.exceptions.Timeout:
        return None, "⏱️ API request timed out. Please try again."
    except Exception as e:
        return None, f"Error: {str(e)}"

def check_api_health():
    """Check if API is accessible"""
    data, error = make_api_request("/health")
    if error:
        return False, error
    return True, data

def get_representatives():
    """Get list of all representatives"""
    data, error = make_api_request("/api/representatives")
    if error:
        return [], error
    return data.get('representatives', []), None

def get_individual_performance(rep_id):
    """Get individual representative performance"""
    data, error = make_api_request("/api/rep_performance", {"rep_id": rep_id})
    return data, error

def get_team_performance():
    """Get team performance"""
    data, error = make_api_request("/api/team_performance")
    return data, error

def get_performance_trends(time_period):
    """Get performance trends"""
    data, error = make_api_request("/api/performance_trends", {"time_period": time_period})
    return data, error


def display_metrics_cards(metrics, title_prefix=""):
    """Display metrics in a card layout"""
    cols = st.columns(4)
    
    metric_items = list(metrics.items())
    for i, (key, value) in enumerate(metric_items[:8]):  # Show up to 8 metrics
        col_idx = i % 4
        with cols[col_idx]:
            # Format the key for display
            display_key = key.replace('_', ' ').title()
            
            # Format the value based on type
            if isinstance(value, float):
                if 'rate' in key.lower() or 'conversion' in key.lower():
                    display_value = f"{value:.1f}%"
                elif 'revenue' in key.lower() or 'value' in key.lower():
                    display_value = f"${value:,.0f}"
                else:
                    display_value = f"{value:.1f}"
            elif isinstance(value, int):
                if 'revenue' in key.lower():
                    display_value = f"${value:,.0f}"
                else:
                    display_value = f"{value:,}"
            else:
                display_value = str(value)
            
            st.metric(label=display_key, value=display_value)


def main():
    """Main Streamlit app"""
    
    # Enhanced Header with custom styling
    st.markdown("""
    <div class="main-header">
        <h1>📊 Sales Performance Analysis Dashboard</h1>
        <p>AI-Powered Insights for Sales Team Excellence</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Enhanced Sidebar
    st.sidebar.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
        <h2 style="color: white; margin: 0; text-align: center;">🔧 Dashboard Controls</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation
    st.sidebar.markdown("### 📋 Navigation")
    page = st.sidebar.selectbox(
        "Choose Analysis View:",
        ["👤 Individual Performance", "👥 Team Performance", "📈 Performance Trends"],
        help="Select the type of analysis you want to view"
    )
    
    # Main content based on selected page
    if page == "👤 Individual Performance":
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem;">
            <h2 style="color: white; margin: 0; text-align: center;">👤 Individual Representative Performance</h2>
            <p style="color: rgba(255,255,255,0.9); text-align: center; margin: 0.5rem 0 0 0;">
                Analyze individual sales representative performance with AI-powered insights
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Get representatives list
        reps, error = get_representatives()
        if error:
            st.error(f"❌ {error}")
            return
        
        if not reps:
            st.warning("⚠️ No representatives found. Please check your data.")
            return
        
        # Representative selection with enhanced styling
        st.markdown("### 🎯 Select Representative")
        rep_options = {f"{rep['name']} (ID: {rep['id']})": rep['id'] for rep in reps}
        selected_rep = st.selectbox(
            "Choose a representative to analyze:", 
            options=list(rep_options.keys()),
            help="Select a sales representative to view their detailed performance analysis"
        )
        
        if selected_rep:
            rep_id = rep_options[selected_rep]
            
            with st.spinner("🔄 Loading performance data..."):
                data, error = get_individual_performance(rep_id)
                
                if error:
                    st.error(f"❌ {error}")
                    return
                
                if data:
                    # Enhanced display with better styling
                    st.markdown(f"""
                    <div style="background: white; padding: 1.5rem; border-radius: 10px; 
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 2rem;">
                        <h3 style="color: #333; margin: 0 0 0.5rem 0;">📊 Performance Report for {data['representative_name']}</h3>
                        <p style="color: #666; margin: 0; font-size: 0.9rem;">Generated: {data['generated_at']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Metrics cards
                    st.markdown("### 📈 Performance Metrics")
                    metrics = data['performance_metrics']
                    display_metrics_cards(metrics)
                    
                    # Performance Summary
                    st.markdown("### 📊 Performance Summary")
                    st.info("📈 Detailed performance metrics are displayed above. Use the metrics cards to analyze performance trends.")
                    
                    # Enhanced AI Analysis Section
                    st.markdown("### 🤖 AI-Powered Analysis")
                    if "LLM analysis unavailable" in data['ai_analysis']:
                        st.warning("⚠️ AI analysis unavailable. Please configure OpenAI API key.")
                    else:
                        st.success("✅ AI Analysis Generated Successfully!")
                    
                    with st.expander("🧠 View AI Analysis", expanded=True):
                        st.markdown(data['ai_analysis'])
                    
    
    elif page == "👥 Team Performance":
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem;">
            <h2 style="color: white; margin: 0; text-align: center;">👥 Team Performance Overview</h2>
            <p style="color: rgba(255,255,255,0.9); text-align: center; margin: 0.5rem 0 0 0;">
                Comprehensive team performance analysis with AI insights
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.spinner("🔄 Loading team performance data..."):
            data, error = get_team_performance()
            
            if error:
                st.error(f"❌ {error}")
                return
            
            if data:
                # Enhanced team overview
                team_metrics = data['team_metrics']
                
                st.markdown("### 📊 Team Overview")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("👥 Total Employees", team_metrics['total_employees'])
                with col2:
                    st.metric("📊 Total Records", f"{team_metrics['total_records']:,}")
                with col3:
                    st.metric("📅 Date Range", team_metrics['date_range'])
                with col4:
                    st.metric("💰 Total Revenue", f"${team_metrics['total_revenue']:,.0f}")
                
                # Team metrics
                st.subheader("📈 Team Metrics")
                display_metrics_cards(team_metrics)
                
                # Team Summary
                st.subheader("📊 Team Performance Summary")
                st.info("📈 Team performance metrics are displayed above. Use the metrics cards to analyze team trends and performance.")
                
                # Top performers
                st.subheader("🏆 Top Performers")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        "🥇 Highest Revenue",
                        team_metrics['top_revenue_rep'],
                        f"${team_metrics['top_revenue']:,.0f}"
                    )
                
                with col2:
                    st.metric(
                        "🎯 Most Leads",
                        team_metrics['top_leads_rep'],
                        f"{team_metrics['top_leads']} leads"
                    )
                
                with col3:
                    st.metric(
                        "📈 Best Conversion",
                        team_metrics['top_conversion_rep'],
                        f"{team_metrics['top_conversion']:.1f}%"
                    )
                
                # AI Analysis
                st.subheader("🤖 Team AI Analysis")
                if "LLM analysis unavailable" in data['ai_analysis']:
                    st.warning("⚠️ AI analysis unavailable. Please configure OpenAI API key.")
                else:
                    st.success("AI Analysis Generated Successfully!")
                
                with st.expander("View Team AI Analysis", expanded=True):
                    st.markdown(data['ai_analysis'])
                
    
    elif page == "📈 Performance Trends":
        st.header("📈 Performance Trends & Forecasting")
        
        # Time period selection
        time_period = st.selectbox(
            "Select Time Period:",
            ["weekly", "monthly", "quarterly"],
            index=1
        )
        
        with st.spinner(f"Loading {time_period} trends data..."):
            data, error = get_performance_trends(time_period)
            
            if error:
                st.error(error)
                return
            
            if data:
                trends_metrics = data['trends_metrics']
                
                # Overview
                st.subheader(f"📊 {time_period.title()} Trends Overview")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Analysis Periods", trends_metrics['num_periods'])
                with col2:
                    st.metric("Latest Leads", f"{trends_metrics['latest_leads']:,}")
                with col3:
                    st.metric("Latest Revenue", f"${trends_metrics['latest_revenue']:,.0f}")
                with col4:
                    st.metric("Lead Growth", f"{trends_metrics['period_lead_growth']:.1f}%")
                
                # Trend indicators
                st.subheader("📊 Trend Indicators")
                col1, col2, col3, col4 = st.columns(4)
                
                trends = [
                    ("📈 Leads Trend", trends_metrics['leads_trend']),
                    ("🎯 Tours Trend", trends_metrics['tours_trend']),
                    ("📋 Apps Trend", trends_metrics['apps_trend']),
                    ("💰 Revenue Trend", trends_metrics['revenue_trend'])
                ]
                
                for i, (label, trend) in enumerate(trends):
                    with [col1, col2, col3, col4][i]:
                        color = "🟢" if trend == "increasing" else "🔴"
                        st.metric(label, f"{color} {trend.title()}")
                
                # Growth metrics
                st.subheader("📈 Growth Analysis")
                display_metrics_cards(trends_metrics)
                
                # Trends Summary
                st.subheader("📊 Trends Summary")
                st.info(f"📈 {time_period.title()} performance trends are displayed above. Use the trend indicators to analyze performance direction.")
                
                # AI Analysis
                st.subheader("🤖 Trends AI Analysis")
                if "LLM analysis unavailable" in data['ai_analysis']:
                    st.warning("⚠️ AI analysis unavailable. Please configure OpenAI API key.")
                else:
                    st.success("AI Analysis Generated Successfully!")
                
                with st.expander("View Trends AI Analysis", expanded=True):
                    st.markdown(data['ai_analysis'])
                
    
    
    # Enhanced Footer
    st.markdown("---")
    st.markdown("""
    <div class="footer">
        <h4 style="margin: 0 0 0.5rem 0; color: white;">📊 Sales Performance Analysis Dashboard</h4>
        <p style="margin: 0; color: rgba(255,255,255,0.8);">
            🚀 Powered by FastAPI + Streamlit + OpenAI | 
            💡 AI-Powered Sales Insights | 
            📈 Real-time Performance Analytics
        </p>
        <p style="margin: 0.5rem 0 0 0; color: rgba(255,255,255,0.6); font-size: 0.9rem;">
            Built with ❤️ for Sales Excellence
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()