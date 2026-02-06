import streamlit as st
import sys
import os
import requests
import pandas as pd
import plotly.express as px

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_admin, get_headers, API_BASE_URL

st.set_page_config(page_title="Admin Dashboard", page_icon="👨‍💼", layout="wide")

require_admin()

st.title("👨‍💼 Admin Dashboard")
st.markdown("---")

# Fetch admin dashboard metrics
try:
    response = requests.get(
        f"{API_BASE_URL}/api/dashboard/admin",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        metrics = response.json()
        
        # Key metrics
        st.markdown("### 📊 System Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Agents", metrics["total_agents"])
            st.metric("Active Agents", metrics["active_agents"])
        
        with col2:
            st.metric("Total Policies", metrics["total_policies"])
        
        with col3:
            st.metric(
                "Total Premium Collected",
                f"₹{metrics['total_premium_collected']:,.2f}"
            )
        
        with col4:
            st.metric(
                "Commission Paid",
                f"₹{metrics['total_commission_paid']:,.2f}"
            )
            st.metric(
                "Commission Pending",
                f"₹{metrics['total_commission_pending']:,.2f}"
            )
        
        st.markdown("---")
        
        # Top performing agents
        st.markdown("### 🏆 Top Performing Agents")
        
        if metrics["top_performing_agents"]:
            top_agents_df = pd.DataFrame(metrics["top_performing_agents"])
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                fig = px.bar(
                    top_agents_df.head(10),
                    x="agent_name",
                    y="total_commission",
                    title="Top 10 Agents by Commission",
                    labels={"agent_name": "Agent", "total_commission": "Total Commission (₹)"},
                    color="total_commission",
                    color_continuous_scale="Blues"
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### Top Performers")
                top_agents_df["total_commission"] = top_agents_df["total_commission"].apply(
                    lambda x: f"₹{x:,.2f}"
                )
                st.dataframe(
                    top_agents_df[["agent_name", "region", "total_policies", "total_commission"]].head(5).rename(columns={
                        "agent_name": "Agent",
                        "region": "Region",
                        "total_policies": "Policies",
                        "total_commission": "Commission"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("No agent data available")
        
        st.markdown("---")
        
        # Policy distribution
        st.markdown("### 📈 Policy Distribution by Type")
        
        if metrics["policy_distribution"]:
            policy_dist_df = pd.DataFrame([
                {"Policy Type": k, "Count": v}
                for k, v in metrics["policy_distribution"].items()
            ])
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.pie(
                    policy_dist_df,
                    values="Count",
                    names="Policy Type",
                    title="Policy Distribution",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(
                    policy_dist_df,
                    x="Policy Type",
                    y="Count",
                    title="Policy Count by Type",
                    color="Policy Type",
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No policy data available")
    
    else:
        st.error("Failed to load admin dashboard")

except Exception as e:
    st.error(f"Error: {str(e)}")
