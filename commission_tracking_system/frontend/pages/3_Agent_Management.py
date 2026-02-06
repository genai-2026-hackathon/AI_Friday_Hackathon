import streamlit as st
import sys
import os
import requests
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_admin, get_headers, API_BASE_URL

st.set_page_config(page_title="Agent Management", page_icon="👥", layout="wide")

require_admin()

st.title("👥 Agent Management")
st.markdown("---")

# Tabs for different operations
tab1, tab2 = st.tabs(["📋 View Agents", "➕ Add New Agent"])

with tab1:
    st.markdown("### All Agents")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/agents/",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            agents = response.json()
            
            if agents:
                agents_df = pd.DataFrame(agents)
                
                # Display dataframe
                display_cols = ["id", "name", "region", "phone",  "annual_target"]
                
                st.dataframe(
                    agents_df[display_cols].rename(columns={
                        "id": "ID",
                        "name": "Name",
                        "region": "Region",
                        "phone": "Phone",
                        
                        "annual_target": "Annual Target (₹)"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                
                st.markdown(f"**Total Agents:** {len(agents)}")
                
                # Edit agent section
                st.markdown("---")
                st.markdown("### ✏️ Edit Agent")
                
                agent_to_edit = st.selectbox(
                    "Select Agent to Edit",
                    options=agents,
                    format_func=lambda x: f"{x['name']} ({x['region']})"
                )
                
                if agent_to_edit:
                    with st.form("edit_agent_form"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            name = st.text_input("Name", value=agent_to_edit["name"])
                            region = st.text_input("Region", value=agent_to_edit["region"])
                            phone = st.text_input("Phone", value=agent_to_edit["phone"] or "")
                        
                        with col2:
                            
                            annual_target = st.number_input(
                                "Annual Target (₹)",
                                value=float(agent_to_edit["annual_target"]),
                                min_value=0.0,
                                step=1000.0
                            )
                        
                        #address = st.text_area("Address", value=agent_to_edit["address"] or "")
                        
                        if st.form_submit_button("💾 Update Agent"):
                            update_data = {
                                "name": name,
                                "region": region,
                                "phone": phone if phone else None,
                                
                                "annual_target": annual_target
                            }
                            
                            try:
                                response = requests.put(
                                    f"{API_BASE_URL}/api/agents/{agent_to_edit['id']}",
                                    headers=get_headers(),
                                    json=update_data
                                )
                                
                                if response.status_code == 200:
                                    st.success("Agent updated successfully!")
                                    st.rerun()
                                else:
                                    st.error(f"Failed to update agent: {response.json().get('detail', 'Unknown error')}")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
            else:
                st.info("No agents found")
        
        else:
            st.error("Failed to load agents")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.markdown("### Add New Agent")
    
    with st.form("add_agent_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Account Information")
            username = st.text_input("Username*", placeholder="agent_username")
            email = st.text_input("Email*", placeholder="agent@example.com")
            password = st.text_input("Password*", type="password", placeholder="Min 6 characters")
            
            st.markdown("#### Personal Information")
            name = st.text_input("Full Name*", placeholder="John Doe")
            phone = st.text_input("Phone", placeholder="+91 1234567890")
        
        with col2:
            st.markdown("#### Location")
            region = st.text_input("Region*", placeholder="Mumbai")
            
            
            st.markdown("#### Targets")
            annual_target = st.number_input("Annual Target (₹)", min_value=0.0, step=1000.0, value=1200000.0)

        submitted = st.form_submit_button("➕ Create Agent", use_container_width=True)

        if submitted:
            if not all([username, email, password, name, region]):
                st.error("Please fill all required fields (marked with *)")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters long")
            else:
                agent_data = {
                    "username": username,
                    "email": email,
                    "password": password,
                    "name": name,
                    "region": region,
                    "phone": phone if phone else None,
                  
                    "annual_target": annual_target
                }
                
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/api/agents/",
                        headers=get_headers(),
                        json=agent_data
                    )
                    
                    if response.status_code == 200:
                        st.success("Agent created successfully!")
                        st.balloons()
                        st.rerun()
                    else:
                        error_detail = response.json().get('detail', 'Unknown error')
                        st.error(f" Failed to create agent: {error_detail}")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
