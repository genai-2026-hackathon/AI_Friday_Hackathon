import streamlit as st
import sys
import os

# Add components to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'components'))

from components.auth import login, logout, is_logged_in

# Page configuration
st.set_page_config(
    page_title="Commission Tracking System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .login-container {
        max-width: 500px;
        margin: 0 auto;
        padding: 2rem;
        background-color: #f0f2f6;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 5px;
    }
    .stButton>button:hover {
        background-color: #1557a0;
    }
    .feature-box {
        background-color: white;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    </style>
""", unsafe_allow_html=True)




def main():
    """Main application entry point"""
    
    # Check if user is already logged in
    if is_logged_in():
        show_home_page()
    else:
        show_login_page()



def agent_dashboard():
    st.header("Agent Dashboard")

def hide_sidebar():
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def show_login_page():
    """Display login page"""
    hide_sidebar()
      
    st.markdown('<div class="main-header">🏢 Agent Commission Tracking System</div>', unsafe_allow_html=True)
    #st.markdown('<div class="sub-header">Streamline your insurance agent performance management</div>', unsafe_allow_html=True)
               
    # Login form
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            #st.markdown('<div class="login-container">', unsafe_allow_html=True)
            st.markdown("Login")
            #st.markdown('</div>', unsafe_allow_html=True)
            
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                if st.button("🚀 Login", use_container_width=True):
                    if username and password:
                        with st.spinner("Authenticating..."):
                            result = login(username, password)
                            
                            if result:
                                st.session_state.access_token = result["access_token"]
                                st.session_state.user_role = result["user_role"]
                                st.session_state.user_id = result["user_id"]
                                st.success("Login successful!")
                                st.rerun()
                    else:
                        st.error("Please enter both username and password")
            
            with col_b:
                st.markdown("")   
            st.markdown("</div>", unsafe_allow_html=True)
    
    # Features section
    st.markdown("---")
    


def show_home_page():
    """Display home page after login"""
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 👤 User Information")
        st.write(f"**Role:** {st.session_state.user_role.upper()}")
        
        st.markdown("---")
        st.markdown("### 📱 Navigation")
        st.info("Use the pages in the sidebar to navigate")
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
    
    # Main content
    st.markdown('<div class="main-header">🏠 Commission Tracking System</div>', unsafe_allow_html=True)
    
    st.markdown("---")

    # Role-based welcome message
    if st.session_state.user_role == "admin":
        st.markdown("""
        ### 👨‍💼 Administrator Dashboard
        
        As an administrator, you have access to:
        
        - **Agent Management**: Create and manage agent profiles
        - **Policy Management**: View all policies across agents
        - **Commission Rules**: Configure commission calculation rules
        - **Admin Dashboard**: View system-wide metrics and analytics
        - **Reports**: Export data for audits and analysis
        - **Audit Logs**: Track all system activities
        
        
        """)
        
        
    
    else:  # Agent
        st.markdown("""
        ### 👨‍💼 Agent Dashboard
        
        Welcome! You can:
        
        - **View Dashboard**: See your performance metrics and KPIs
        - **Add Policies**: Record new policy sales
        - **Track Commissions**: Monitor your commission earnings
        - **Export Reports**: Download your performance data
        
         """)
        
        
    st.markdown("---")
    #st.info("💡 **Tip:** Navigate using the sidebar menu to access different features of the system")
   
   

if __name__ == "__main__":
    main()
