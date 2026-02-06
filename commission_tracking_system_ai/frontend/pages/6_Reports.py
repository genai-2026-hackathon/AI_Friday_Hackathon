import streamlit as st
import sys
import os
import requests
import pandas as pd
from io import BytesIO

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_login, get_headers, API_BASE_URL

st.set_page_config(page_title="Reports & Export", page_icon="📊", layout="wide")

require_login()

st.title("Reports & Data Export")
st.markdown("---")

st.markdown("Export Data for Audits and Analysis")

# Export options
col1, col2 = st.columns(2)

with col1:
    st.markdown("Commission Reports")
    
    # Agent filter for commissions
    if st.session_state.user_role == "admin":
        try:
            agents_response = requests.get(
                f"{API_BASE_URL}/api/agents/",
                headers=get_headers()
            )
            
            if agents_response.status_code == 200:
                agents = agents_response.json()
                agent_options = {"All Agents": None}
                agent_options.update({f"{a['name']} ({a['region']})": a['id'] for a in agents})
                
                selected_agent_comm = st.selectbox(
                    "Filter Commissions by Agent",
                    options=list(agent_options.keys()),
                    key="comm_agent_filter"
                )
                filter_agent_id_comm = agent_options[selected_agent_comm]
            else:
                filter_agent_id_comm = None
        except:
            filter_agent_id_comm = None
    else:
        # Get current agent's ID
        try:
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
                filter_agent_id_comm = current_agent["id"] if current_agent else None
            else:
                filter_agent_id_comm = None
        except:
            filter_agent_id_comm = None
    
    format_comm = st.radio(
        "Export Format",
        options=["excel", "csv"],
        format_func=lambda x: x.upper(),
        key="comm_format"
    )
    
    if st.button("Download Commissions Report", use_container_width=True):
        try:
            params = {"format": format_comm}
            if filter_agent_id_comm:
                params["agent_id"] = filter_agent_id_comm
            
            response = requests.get(
                f"{API_BASE_URL}/api/export/commissions",
                headers=get_headers(),
                params=params
            )
            
            if response.status_code == 200:
                filename = f"commissions_report.{format_comm}"
                if format_comm == "excel":
                    mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    filename = "commissions_report.xlsx"
                else:
                    mime_type = "text/csv"
                    filename = "commissions_report.csv"
                
                st.download_button(
                    label=f"Save {filename}",
                    data=response.content,
                    file_name=filename,
                    mime=mime_type,
                    use_container_width=True
                )
                st.success("Report ready for download!")
            else:
                st.error("Failed to generate report")
        except Exception as e:
            st.error(f"Error: {str(e)}")

with col2:
    st.markdown("Policy Reports")
    
    # Agent filter for policies
    if st.session_state.user_role == "admin":
        try:
            agents_response = requests.get(
                f"{API_BASE_URL}/api/agents/",
                headers=get_headers()
            )
            
            if agents_response.status_code == 200:
                agents = agents_response.json()
                agent_options_pol = {"All Agents": None}
                agent_options_pol.update({f"{a['name']} ({a['region']})": a['id'] for a in agents})
                
                selected_agent_pol = st.selectbox(
                    "Filter Policies by Agent",
                    options=list(agent_options_pol.keys()),
                    key="pol_agent_filter"
                )
                filter_agent_id_pol = agent_options_pol[selected_agent_pol]
            else:
                filter_agent_id_pol = None
        except:
            filter_agent_id_pol = None
    else:
        # Get current agent's ID
        try:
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
                filter_agent_id_pol = current_agent["id"] if current_agent else None
            else:
                filter_agent_id_pol = None
        except:
            filter_agent_id_pol = None
    
    format_pol = st.radio(
        "Export Format",
        options=["excel", "csv"],
        format_func=lambda x: x.upper(),
        key="pol_format"
    )
    
    if st.button("Download Policies Report", use_container_width=True):
        try:
            params = {"format": format_pol}
            if filter_agent_id_pol:
                params["agent_id"] = filter_agent_id_pol
            
            response = requests.get(
                f"{API_BASE_URL}/api/export/policies",
                headers=get_headers(),
                params=params
            )
            
            if response.status_code == 200:
                if format_pol == "excel":
                    mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    filename = "policies_report.xlsx"
                else:
                    mime_type = "text/csv"
                    filename = "policies_report.csv"
                
                st.download_button(
                    label=f"💾 Save {filename}",
                    data=response.content,
                    file_name=filename,
                    mime=mime_type,
                    use_container_width=True
                )
                st.success("Report ready for download!")
            else:
                st.error("Failed to generate report")
        except Exception as e:
            st.error(f"Error: {str(e)}")



# Export options
col1, col2 = st.columns(2)

with col1:
# Admin-only export
    if st.session_state.user_role == "admin":
        st.markdown("---")
        st.markdown("Agent Reports (Admin Only)")
        
        format_agents = st.radio(
            "Export Format",
            options=["excel", "csv"],
            format_func=lambda x: x.upper(),
            key="agents_format",
            horizontal=True
        )
        
        if st.button("Download Agents Report", use_container_width=False):
            try:
                response = requests.get(
                    f"{API_BASE_URL}/api/export/agents",
                    headers=get_headers(),
                    params={"format": format_agents}
                )
                
                if response.status_code == 200:
                    if format_agents == "excel":
                        mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        filename = "agents_report.xlsx"
                    else:
                        mime_type = "text/csv"
                        filename = "agents_report.csv"
                    
                    st.download_button(
                        label=f"💾 Save {filename}",
                        data=response.content,
                        file_name=filename,
                        mime=mime_type
                    )
                    st.success("Report ready for download!")
                else:
                    st.error("Failed to generate report")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    st.markdown("---")


with col2:

# Admin-only export
    if st.session_state.user_role == "admin":
        st.markdown("Agent Reports (Admin Only)")
        st.markdown("---")

        format_agents = st.radio(
            "Export Format",
            options=["excel", "csv"],
            format_func=lambda x: x.upper(),
            key="agents_format",
            horizontal=True
        )
        
        if st.button("Download Agents Report", use_container_width=False):
            try:
                response = requests.get(
                    f"{API_BASE_URL}/api/audit-logs",
                    headers=get_headers(),
                    params={"format": format_agents}
                )
                
                if response.status_code == 200:
                    if format_agents == "excel":
                        mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        filename = "agents_report.xlsx"
                    else:
                        mime_type = "text/csv"
                        filename = "audit_logs.csv"
                    
                    st.download_button(
                        label=f"💾 Save {filename}",
                        data=response.content,
                        file_name=filename,
                        mime=mime_type
                    )
                    st.success("Report ready for download!")
                else:
                    st.error("Failed to generate report")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    st.markdown("---")

