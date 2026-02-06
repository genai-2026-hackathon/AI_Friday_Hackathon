import streamlit as st
import requests
from typing import Optional, Dict


API_BASE_URL = "http://localhost:8000"


def login(username: str, password: str) -> Optional[Dict]:
    """
    Login user and return token information
    """
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/login",
            data={
                "username": username,
                "password": password
            }
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error("Invalid username or password")
            return None
    except Exception as e:
        st.error(f"Error connecting to server: {str(e)}")
        return None


def logout():
    """Clear session state"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def is_logged_in() -> bool:
    """Check if user is logged in"""
    return "access_token" in st.session_state and st.session_state.access_token is not None


def get_headers() -> Dict[str, str]:
    """Get authorization headers for API requests"""
    if not is_logged_in():
        return {}
    
    return {
        "Authorization": f"Bearer {st.session_state.access_token}"
    }


def require_login():
    """Require user to be logged in"""
    if not is_logged_in():
        st.switch_page("app.py")    
        #st.warning("Please login to access this page")
        #st.stop()

    
def require_admin():
    """Require user to be admin"""
    require_login()
    if st.session_state.get("user_role") != "admin":
        st.error("You don't have permission to access this page")
        st.stop()


def get_current_user_info():
    """Get current user information from API"""
    if not is_logged_in():
        return None
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/auth/me",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            return response.json()
        return None
    except Exception:
        return None
