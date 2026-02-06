import streamlit as st
import sys
import os
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_login, get_headers, API_BASE_URL

st.set_page_config(page_title="Agent Dashboard", page_icon="📊", layout="wide")

require_login()

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Agent Dashboard")
st.markdown("---")

# Get agent ID from user
if st.session_state.user_role == "agent":
    # Get agent profile for current user
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/agents/",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            agents = response.json()
            # Find agent with matching user_id
            current_agent = next(
                (agent for agent in agents if agent["user_id"] == st.session_state.user_id),
                None
            )
            
            if current_agent:
                agent_id = current_agent["id"]
            else:
                st.error("Agent profile not found")
                st.stop()
        else:
            st.error("Failed to load agent data")
            st.stop()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.stop()
else:
    # Admin can view any agent's dashboard
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/agents/",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            agents = response.json()
            agent_names = {agent["id"]: f"{agent['name']} ({agent['region']})" for agent in agents}
            
            selected_agent_id = st.selectbox(
                "Select Agent",
                options=list(agent_names.keys()),
                format_func=lambda x: agent_names[x]
            )
            agent_id = selected_agent_id
        else:
            st.error("Failed to load agents")
            st.stop()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.stop()

# Fetch dashboard metrics
try:
    response = requests.get(
        f"{API_BASE_URL}/api/dashboard/agent/{agent_id}",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        metrics = response.json()
        
        # Display key metrics
        st.markdown("### 📈 Performance Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Policies",
                metrics["total_policies"],
                help="Total number of policies sold"
            )
        
        with col2:
            st.metric(
                "Total Premium Sold",
                f"₹{metrics['total_premium_sold']:,.2f}",
                help="Total premium amount from all policies"
            )
        
        with col3:
            st.metric(
                "Total Commission",
                f"₹{metrics['total_commission_earned']:,.2f}",
                help="Total commission earned"
            )
        
        with col4:
            st.metric(
                "Pending Commission",
                f"₹{metrics['pending_commission']:,.2f}",
                delta=f"-₹{metrics['paid_commission']:,.2f}",
                delta_color="inverse",
                help="Commission pending payment"
            )
        
        st.markdown("---")
        
        # # Target achievement
        # st.markdown("### 🎯 Target Achievement")
        
        # col1, col2 = st.columns([2, 1])
        
        # with col1:
        #     # Progress bar
        #     progress_percentage = min(metrics["target_achievement_percentage"], 100)
            
        #     fig = go.Figure(go.Indicator(
        #         mode="gauge+number+delta",
        #         value=metrics["target_achievement_percentage"],
        #         domain={'x': [0, 1], 'y': [0, 1]},
        #         title={'text': "Monthly Target Achievement", 'font': {'size': 24}},
        #         delta={'reference': 100, 'increasing': {'color': "green"}},
        #         gauge={
        #             'axis': {'range': [None, 150], 'tickwidth': 1, 'tickcolor': "darkblue"},
        #             'bar': {'color': "darkblue"},
        #             'bgcolor': "white",
        #             'borderwidth': 2,
        #             'bordercolor': "gray",
        #             'steps': [
        #                 {'range': [0, 50], 'color': '#ffcccc'},
        #                 {'range': [50, 80], 'color': '#ffffcc'},
        #                 {'range': [80, 100], 'color': '#ccffcc'},
        #                 {'range': [100, 150], 'color': '#ccffff'}
        #             ],
        #             'threshold': {
        #                 'line': {'color': "red", 'width': 4},
        #                 'thickness': 0.75,
        #                 'value': 100
        #             }
        #         }
        #     ))
            
        #     fig.update_layout(height=300)
        #     st.plotly_chart(fig, use_container_width=True)
        
        # with col2:
        #     st.markdown("#### Target Details")
        #     st.metric("Monthly Target", f"₹{metrics['monthly_target']:,.2f}")
        #     st.metric("Monthly Sales", f"₹{metrics['monthly_sales']:,.2f}")
        #     st.metric("Achievement %", f"{metrics['target_achievement_percentage']:.2f}%")
        
        # st.markdown("---")
        
        # Recent policies and commissions
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📋 Recent Policies")
            
            if metrics["recent_policies"]:
                policies_df = pd.DataFrame(metrics["recent_policies"])
                policies_df["issue_date"] = pd.to_datetime(policies_df["issue_date"]).dt.strftime("%Y-%m-%d")
                policies_df["premium_amount"] = policies_df["premium_amount"].apply(lambda x: f"₹{x:,.2f}")
                
                display_cols = ["policy_number", "policy_type", "customer_name", "premium_amount", "issue_date"]
                st.dataframe(
                    policies_df[display_cols].rename(columns={
                        "policy_number": "Policy #",
                        "policy_type": "Type",
                        "customer_name": "Customer",
                        "premium_amount": "Premium",
                        "issue_date": "Date"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No policies found")
        
        with col2:
            st.markdown("### 💰 Recent Commissions")
            
            if metrics["recent_commissions"]:
                commissions_df = pd.DataFrame(metrics["recent_commissions"])
                commissions_df["calculation_date"] = pd.to_datetime(commissions_df["calculation_date"]).dt.strftime("%Y-%m-%d")
                commissions_df["commission_amount"] = commissions_df["commission_amount"].apply(lambda x: f"₹{x:,.2f}")
                commissions_df["status"] = commissions_df["is_paid"].apply(lambda x: "✅ Paid" if x else "⏳ Pending")
                
                display_cols = ["policy_id", "commission_amount", "status", "calculation_date"]
                st.dataframe(
                    commissions_df[display_cols].rename(columns={
                        "policy_id": "Policy ID",
                        "commission_amount": "Amount",
                        "status": "Status",
                        "calculation_date": "Date"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No commissions found")
        
        st.markdown("---")
        
        # Commission breakdown
        st.markdown("### 💵 Commission Breakdown")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart for paid vs pending
            fig = px.pie(
                values=[metrics["paid_commission"], metrics["pending_commission"]],
                names=["Paid", "Pending"],
                title="Commission Status",
                color_discrete_sequence=["#00cc96", "#ffa15a"]
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Summary table
            summary_data = {
                "Category": ["Total Earned", "Paid", "Pending"],
                "Amount (₹)": [
                    f"{metrics['total_commission_earned']:,.2f}",
                    f"{metrics['paid_commission']:,.2f}",
                    f"{metrics['pending_commission']:,.2f}"
                ]
            }
            st.table(pd.DataFrame(summary_data))
    
    else:
        st.error("Failed to load dashboard metrics")

except Exception as e:
    st.error(f"Error loading dashboard: {str(e)}")
