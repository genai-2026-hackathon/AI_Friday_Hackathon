"""
Enhanced Admin AI Assistant - Streamlit App
- Improved UI with metrics and suggestions
- Better error handling
- Query history and analytics
- Export chat functionality
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from agent import generate_sql, generate_answer, classify_intent, refine_query_with_context
from db_reader import run_safe_query, get_database_stats
import json


# -------------------------------------------------
# Page Configuration
# -------------------------------------------------
st.set_page_config(
    page_title="Admin AI Assistant – Commission System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -------------------------------------------------
# Custom CSS
# -------------------------------------------------
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .stChatMessage {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .suggestion-box {
        background-color: #e8f4f8;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)


# -------------------------------------------------
# Initialize Session State
# -------------------------------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "query_count" not in st.session_state:
    st.session_state.query_count = 0

if "successful_queries" not in st.session_state:
    st.session_state.successful_queries = 0

if "show_suggestions" not in st.session_state:
    st.session_state.show_suggestions = True


# -------------------------------------------------
# Sidebar - Database Stats and Settings
# -------------------------------------------------
with st.sidebar:
    st.markdown("### 📊 Database Overview")
    
    try:
        stats = get_database_stats()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Agents", stats.get("total_agents", 0))
            st.metric("Total Policies", stats.get("total_policies", 0))
        
        with col2:
            st.metric("Total Commissions", f"${stats.get('total_commissions', 0):,.2f}")
            st.metric("Pending Amount", f"${stats.get('pending_commissions', 0):,.2f}")
        
    except Exception as e:
        st.error("Unable to load database stats")
    
    st.markdown("---")
    
    st.markdown("### ⚙️ Settings")
    
    show_intent = st.checkbox("Show Query Intent", value=False)
    show_confidence = st.checkbox("Show Confidence Score", value=False)
    st.session_state.show_suggestions = st.checkbox("Show Query Suggestions", value=True)
    
    st.markdown("---")
    
    st.markdown("### 📈 Session Stats")
    st.write(f"**Queries Asked:** {st.session_state.query_count}")
    st.write(f"**Successful:** {st.session_state.successful_queries}")
    
    if st.session_state.query_count > 0:
        success_rate = (st.session_state.successful_queries / st.session_state.query_count) * 100
        st.write(f"**Success Rate:** {success_rate:.1f}%")
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.query_count = 0
        st.session_state.successful_queries = 0
        st.rerun()
    
    if st.button("💾 Export Chat", use_container_width=True):
        if st.session_state.chat_history:
            chat_export = {
                "timestamp": datetime.now().isoformat(),
                "total_messages": len(st.session_state.chat_history),
                "conversation": st.session_state.chat_history
            }
            
            st.download_button(
                label="Download JSON",
                data=json.dumps(chat_export, indent=2),
                file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )


# -------------------------------------------------
# Main Content
# -------------------------------------------------
st.markdown('<div class="main-header">🤖 Admin AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Ask questions about agents, policies, targets, and commissions in natural language</div>', unsafe_allow_html=True)


# -------------------------------------------------
# Query Suggestions (Expandable)
# -------------------------------------------------
if st.session_state.show_suggestions and len(st.session_state.chat_history) == 0:
    with st.expander("💡 Example Questions You Can Ask", expanded=True):
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📊 Analytics & Performance**")
            suggestions_1 = [
                "How many agents do we have?",
                "Who are the top 5 performing agents?",
                "What's the total commission paid this month?",
                "Show me agents who haven't met their monthly target",
                "What's the average commission per agent?"
            ]
            for suggestion in suggestions_1:
                if st.button(suggestion, key=f"sug1_{suggestion}", use_container_width=True):
                    st.session_state.suggestion_clicked = suggestion
        
        with col2:
            st.markdown("**🏆 Specific Queries**")
            suggestions_2 = [
                "How many life insurance policies have been sold?",
                "What's the total value of unpaid commissions?",
                "Show me agents in the Mumbai region",
                "Which policy type generates the most commission?",
                "How many policies were sold last month?"
            ]
            for suggestion in suggestions_2:
                if st.button(suggestion, key=f"sug2_{suggestion}", use_container_width=True):
                    st.session_state.suggestion_clicked = suggestion


# -------------------------------------------------
# Handle Suggestion Click
# -------------------------------------------------
if hasattr(st.session_state, 'suggestion_clicked'):
    user_question = st.session_state.suggestion_clicked
    del st.session_state.suggestion_clicked
    
    # Process the suggestion as if user typed it
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })
    st.session_state.query_count += 1
    
    # Process query (will be handled below)
else:
    user_question = None


# -------------------------------------------------
# Render Chat History
# -------------------------------------------------
for i, msg in enumerate(st.session_state.chat_history):
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        
        # Show metadata if available
        if msg["role"] == "assistant" and "metadata" in msg:
            metadata = msg["metadata"]
            
            if show_intent and "intent" in metadata:
                st.caption(f"🎯 Intent: {metadata['intent']}")
            
            if show_confidence and "confidence" in metadata:
                confidence = metadata["confidence"]
                st.caption(f"📊 Confidence: {confidence:.1%}")


# -------------------------------------------------
# Chat Input
# -------------------------------------------------
if not user_question:
    user_question = st.chat_input("Ask an admin-level question...")


# -------------------------------------------------
# Process User Query
# -------------------------------------------------
if user_question:
    # Show user message if not from suggestion
    if not any(msg["content"] == user_question for msg in st.session_state.chat_history[-1:]):
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })
        st.session_state.query_count += 1
        
        with st.chat_message("user"):
            st.write(user_question)
    
    # Process assistant response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Analyzing your question..."):
            try:
                # Refine query with context
                refined_question = refine_query_with_context(
                    user_question,
                    st.session_state.chat_history[:-1]
                )
                
                # Generate SQL with intent and confidence
                sql, intent, confidence = generate_sql(
                    refined_question,
                    st.session_state.chat_history[:-1]
                )
                
                # Show processing indicator
                status_container = st.empty()
                status_container.info(f"🔍 Understanding intent: {intent}")
                
                # Run database query
                df = run_safe_query(sql)
                
                status_container.info("💡 Generating response...")
                
                # Generate natural language answer
                answer = generate_answer(
                    user_question,
                    st.session_state.chat_history[:-1],
                    df,
                    intent
                )
                
                # Clear status
                status_container.empty()
                
                # Display answer
                st.write(answer)
                
                # Save assistant response with metadata
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "metadata": {
                        "intent": intent,
                        "confidence": confidence,
                        "result_count": len(df),
                        "timestamp": datetime.now().isoformat()
                    }
                })
                
                st.session_state.successful_queries += 1
                
                # Show data preview if results exist
                if not df.empty and len(df) <= 20:
                    with st.expander("📊 View Data Details"):
                        st.dataframe(df, use_container_width=True)
                
                # Show confidence indicator
                if confidence < 0.6:
                    st.warning("⚠️ Low confidence in this answer. Please verify the results.")
                
            except ValueError as ve:
                error_msg = f"⚠️ {str(ve)}"
                st.error(error_msg)
                
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_msg,
                    "metadata": {
                        "error": True,
                        "timestamp": datetime.now().isoformat()
                    }
                })
            
            except Exception as e:
                error_msg = f"❌ I encountered an error: {str(e)}\n\nPlease try rephrasing your question or ask something else."
                st.error(error_msg)
                
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_msg,
                    "metadata": {
                        "error": True,
                        "timestamp": datetime.now().isoformat()
                    }
                })
    
    # Rerun to show new message
    st.rerun()


# -------------------------------------------------
# Help Section (Bottom)
# -------------------------------------------------
with st.expander("ℹ️ How to Use This Assistant"):
    st.markdown("""
    ### Tips for Better Results:
    
    1. **Be Specific**: Instead of "show me data", ask "show me top 5 agents by commission"
    2. **Use Business Terms**: The assistant understands:
       - "agents" (not users)
       - "commissions" or "earnings"
       - "policies sold" or "sales"
       - "targets" for goals
    
    3. **Ask Follow-up Questions**: You can ask "what about their targets?" after asking about agents
    
    4. **Supported Query Types**:
       - Counting: "How many agents/policies/commissions?"
       - Rankings: "Who are the top 10 performers?"
       - Aggregations: "What's the total/average commission?"
       - Filtering: "Show me agents in Mumbai region"
       - Comparisons: "Which policy type is most profitable?"
    
    ### What the Assistant Can Do:
    - ✅ Count records (agents, policies, commissions)
    - ✅ Calculate totals, averages, sums
    - ✅ Find top/bottom performers
    - ✅ Filter by region, type, status
    - ✅ Compare different metrics
    - ✅ Track targets and achievements
    
    ### What the Assistant Cannot Do:
    - ❌ Modify or delete data
    - ❌ Create new records
    - ❌ Access external data
    - ❌ Predict future trends (only historical data)
    """)
