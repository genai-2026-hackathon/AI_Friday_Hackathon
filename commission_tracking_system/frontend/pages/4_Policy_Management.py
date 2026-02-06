import streamlit as st
import sys
import os
import requests
import pandas as pd
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_login, get_headers, API_BASE_URL

st.set_page_config(page_title="Policy Management", page_icon="📄", layout="wide")

require_login()

st.title("📄 Policy Management")
st.markdown("---")

# Tabs
tab1, tab2 = st.tabs(["📋 View Policies", "➕ Add New Policy"])

with tab1:
    st.markdown("### All Policies")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.session_state.user_role == "admin":
            # Get all agents for filter
            try:
                agents_response = requests.get(
                    f"{API_BASE_URL}/api/agents/",
                    headers=get_headers()
                )
                
                if agents_response.status_code == 200:
                    agents = agents_response.json()
                    agent_options = {"All Agents": None}
                    agent_options.update({f"{a['name']} ({a['region']})": a['id'] for a in agents})
                    
                    selected_agent = st.selectbox("Filter by Agent", options=list(agent_options.keys()))
                    filter_agent_id = agent_options[selected_agent]
                else:
                    filter_agent_id = None
            except:
                filter_agent_id = None
        else:
            filter_agent_id = None
    
    try:
        # Fetch policies
        if st.session_state.user_role == "admin":
            if filter_agent_id:
                response = requests.get(
                    f"{API_BASE_URL}/api/policies/agent/{filter_agent_id}",
                    headers=get_headers()
                )
            else:
                response = requests.get(
                    f"{API_BASE_URL}/api/policies/",
                    headers=get_headers()
                )
        else:
            # Get agent profile
            agents_response = requests.get(
                f"{API_BASE_URL}/api/agents/",
                headers=get_headers()
            )
            if agents_response.status_code == 200:
                agents = agents_response.json()
                current_agent = next(
                    (agent for agent in agents if agent["user_id"] == st.session_state.user_id),
                    None
                )
                if current_agent:
                    response = requests.get(
                        f"{API_BASE_URL}/api/policies/agent/{current_agent['id']}",
                        headers=get_headers()
                    )
                else:
                    st.error("Agent profile not found")
                    st.stop()
            else:
                st.error("Failed to load agent data")
                st.stop()
        
        if response.status_code == 200:
            policies = response.json()
            
            if policies:
                policies_df = pd.DataFrame(policies)
                policies_df["issue_date"] = pd.to_datetime(policies_df["issue_date"]).dt.strftime("%Y-%m-%d")
                policies_df["premium_display"] = policies_df["premium_amount"].apply(lambda x: f"₹{x:,.2f}")
                
                st.dataframe(
                    policies_df[["policy_number", "policy_type", "customer_name",  
                                "premium_display", "tenure_months", "issue_date"]].rename(columns={
                        "policy_number": "Policy Number",
                        "policy_type": "Type",
                        "customer_name": "Customer",

                        "premium_display": "Premium",
                        "tenure_months": "Tenure (Months)",
                        "issue_date": "Issue Date"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                
                st.markdown(f"**Total Policies:** {len(policies)}")
                st.markdown(f"**Total Premium:** ₹{policies_df['premium_amount'].sum():,.2f}")
            else:
                st.info("No policies found")
        else:
            st.error("Failed to load policies")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.markdown("### Add New Policy")
    
    # Get agents list
    try:
        agents_response = requests.get(
            f"{API_BASE_URL}/api/agents/",
            headers=get_headers()
        )
        
        if agents_response.status_code == 200:
            agents = agents_response.json()
            
            # If agent, pre-select their ID
            if st.session_state.user_role == "agent":
                current_agent = next(
                    (agent for agent in agents if agent["user_id"] == st.session_state.user_id),
                    None
                )
                default_agent_id = current_agent["id"] if current_agent else agents[0]["id"]
            else:
                default_agent_id = agents[0]["id"] if agents else None
            
            with st.form("add_policy_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### Policy Information")
                    policy_number = st.text_input(
                        "Policy Number*",
                        placeholder="Leave empty for auto-generation",
                        help="Auto-generated if left empty"
                    )
                    
                    # Agent selection
                    if st.session_state.user_role == "admin":
                        agent_options = {f"{a['name']} ({a['region']})": a['id'] for a in agents}
                        selected_agent_name = st.selectbox(
                            "Select Agent*",
                            options=list(agent_options.keys()),
                            index=0
                        )
                        agent_id = agent_options[selected_agent_name]
                        st.info(f"Policy will be created for: {current_agent['name']}")
                    else:
                        agent_id = default_agent_id
                        st.info(f"Policy will be created for: {current_agent['name']}")
                    
                    policy_type = st.selectbox(
                        "Policy Type*",
                        options=["life", "health", "vehicle", "property"],
                        format_func=lambda x: x.title()
                    )
                    
                    premium_amount = st.number_input(
                        "Premium Amount (₹)*",
                        min_value=0.0,
                        step=1000.0,
                        value=50000.0
                    )
                    
                    tenure_months = st.number_input(
                        "Tenure (Months)*",
                        min_value=1,
                        max_value=600,
                        value=12,
                        step=1
                    )
                
                with col2:
                    st.markdown("#### Customer Information")
                    customer_name = st.text_input("Customer Name*", placeholder="John Doe")
                    
                    customer_phone = st.text_input("Customer Phone", placeholder="+91 1234567890")
                
                submitted = st.form_submit_button("➕ Create Policy", use_container_width=True)
                
                if submitted:
                    if not all([customer_name, premium_amount > 0, tenure_months > 0]):
                        st.error("Please fill all required fields (marked with *)")
                    else:
                        policy_data = {
                            "policy_number": policy_number if policy_number else f"POL-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                            "agent_id": agent_id,
                            "policy_type": policy_type,
                            "customer_name": customer_name,
                          
                            "customer_phone": customer_phone if customer_phone else None,
                            "premium_amount": premium_amount,
                            "tenure_months": tenure_months
                        }
                        
                        try:
                            response = requests.post(
                                f"{API_BASE_URL}/api/policies/",
                                headers=get_headers(),
                                json=policy_data
                            )
                            
                            if response.status_code == 200:
                                st.success("✅ Policy created successfully! ")
                                st.balloons()
                                st.rerun()
                            else:
                                error_detail = response.json().get('detail', 'Unknown error')
                                st.error(f"❌ Failed to create policy: {error_detail}")
                        
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
        else:
            st.error("Failed to load agents")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
