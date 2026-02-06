import streamlit as st
import sys
import os
import requests
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'components'))
from auth import require_admin, get_headers, API_BASE_URL

st.set_page_config(page_title="Commission Rules", page_icon="⚙️", layout="wide")

require_admin()

st.title("⚙️ Commission Rules Management")
st.markdown("---")

# Tabs
tab1, tab2 = st.tabs(["📋 View Rules", "➕ Add New Rule"])

with tab1:
    st.markdown("### All Commission Rules")
    
    # Filter
    show_active_only = st.checkbox("Show only active rules", value=True)
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/commission-rules/",
            params={"active_only": show_active_only},
            headers=get_headers()
        )
        
        if response.status_code == 200:
            rules = response.json()
            
            if rules:
                rules_df = pd.DataFrame(rules)
                
                st.dataframe(
                    rules_df[[
                        "rule_name", "policy_type", "min_premium", "max_premium",
                        "min_tenure", "max_tenure", "commission_rate", "flat_bonus", "is_active"
                    ]].rename(columns={
                        "rule_name": "Rule Name",
                        "policy_type": "Policy Type",
                        "min_premium": "Min Premium (₹)",
                        "max_premium": "Max Premium (₹)",
                        "min_tenure": "Min Tenure (Mo)",
                        "max_tenure": "Max Tenure (Mo)",
                        "commission_rate": "Rate (%)",
                        "flat_bonus": "Flat Bonus (₹)",
                        "is_active": "Active"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                
                st.markdown(f"**Total Rules:** {len(rules)}")
                
                # Edit rule
                st.markdown("---")
                st.markdown("### ✏️ Edit Rule")
                
                rule_to_edit = st.selectbox(
                    "Select Rule to Edit",
                    options=rules,
                    format_func=lambda x: f"{x['rule_name']} ({x['policy_type']})"
                )
                
                if rule_to_edit:
                    with st.form("edit_rule_form"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            rule_name = st.text_input("Rule Name", value=rule_to_edit["rule_name"])
                            
                            min_premium = st.number_input(
                                "Minimum Premium (₹)",
                                value=float(rule_to_edit["min_premium"]),
                                min_value=0.0,
                                step=1000.0
                            )
                            
                            max_premium = st.number_input(
                                "Maximum Premium (₹) - Leave 0 for unlimited",
                                value=float(rule_to_edit["max_premium"]) if rule_to_edit["max_premium"] else 0.0,
                                min_value=0.0,
                                step=1000.0
                            )
                            
                            commission_rate = st.number_input(
                                "Commission Rate (%)",
                                value=float(rule_to_edit["commission_rate"]),
                                min_value=0.0,
                                max_value=100.0,
                                step=0.5
                            )
                        
                        with col2:
                            min_tenure = st.number_input(
                                "Minimum Tenure (Months)",
                                value=int(rule_to_edit["min_tenure"]),
                                min_value=0,
                                step=1
                            )
                            
                            max_tenure = st.number_input(
                                "Maximum Tenure (Months) - Leave 0 for unlimited",
                                value=int(rule_to_edit["max_tenure"]) if rule_to_edit["max_tenure"] else 0,
                                min_value=0,
                                step=1
                            )
                            
                            flat_bonus = st.number_input(
                                "Flat Bonus (₹)",
                                value=float(rule_to_edit["flat_bonus"]),
                                min_value=0.0,
                                step=100.0
                            )
                            
                            is_active = st.checkbox("Is Active", value=rule_to_edit["is_active"])
                        
                        if st.form_submit_button("💾 Update Rule"):
                            update_data = {
                                "rule_name": rule_name,
                                "min_premium": min_premium,
                                "max_premium": max_premium if max_premium > 0 else None,
                                "min_tenure": min_tenure,
                                "max_tenure": max_tenure if max_tenure > 0 else None,
                                "commission_rate": commission_rate,
                                "flat_bonus": flat_bonus,
                                "is_active": is_active
                            }
                            
                            try:
                                response = requests.put(
                                    f"{API_BASE_URL}/api/commission-rules/{rule_to_edit['id']}",
                                    headers=get_headers(),
                                    json=update_data
                                )
                                
                                if response.status_code == 200:
                                    st.success("Rule updated successfully!")
                                    st.rerun()
                                else:
                                    st.error(f"Failed to update rule: {response.json().get('detail', 'Unknown error')}")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
            else:
                st.info("No commission rules found")
        else:
            st.error("Failed to load commission rules")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.markdown("### Add New Commission Rule")
    
    with st.form("add_rule_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Basic Information")
            rule_name = st.text_input("Rule Name*", placeholder="e.g., Life Insurance - Premium")
            
            policy_type = st.selectbox(
                "Policy Type*",
                options=["life", "health", "vehicle", "property"],
                format_func=lambda x: x.title()
            )
            
            st.markdown("#### Premium Range")
            min_premium = st.number_input(
                "Minimum Premium (₹)",
                min_value=0.0,
                step=1000.0,
                value=0.0
            )
            
            max_premium = st.number_input(
                "Maximum Premium (₹) - Leave 0 for unlimited",
                min_value=0.0,
                step=1000.0,
                value=0.0
            )
        
        with col2:
            st.markdown("#### Tenure Range")
            min_tenure = st.number_input(
                "Minimum Tenure (Months)",
                min_value=0,
                step=1,
                value=12
            )
            
            max_tenure = st.number_input(
                "Maximum Tenure (Months) - Leave 0 for unlimited",
                min_value=0,
                step=1,
                value=0
            )
            
            st.markdown("#### Commission Details")
            commission_rate = st.number_input(
                "Commission Rate (%)*",
                min_value=0.0,
                max_value=100.0,
                step=0.5,
                value=10.0
            )
            
            flat_bonus = st.number_input(
                "Flat Bonus (₹)",
                min_value=0.0,
                step=100.0,
                value=0.0
            )
        
        is_active = st.checkbox("Active", value=True)
        
        submitted = st.form_submit_button("➕ Create Rule", use_container_width=True)
        
        if submitted:
            if not all([rule_name, commission_rate >= 0]):
                st.error("Please fill all required fields (marked with *)")
            else:
                rule_data = {
                    "rule_name": rule_name,
                    "policy_type": policy_type,
                    "min_premium": min_premium,
                    "max_premium": max_premium if max_premium > 0 else None,
                    "min_tenure": min_tenure,
                    "max_tenure": max_tenure if max_tenure > 0 else None,
                    "commission_rate": commission_rate,
                    "flat_bonus": flat_bonus,
                    "is_active": is_active
                }
                
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/api/commission-rules/",
                        headers=get_headers(),
                        json=rule_data
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Commission rule created successfully!")
                        st.balloons()
                        st.rerun()
                    else:
                        error_detail = response.json().get('detail', 'Unknown error')
                        st.error(f"❌ Failed to create rule: {error_detail}")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Rule explanation
st.markdown("---")
st.markdown("### 📚 How Commission Rules Work")

st.info("""
**Commission Calculation Formula:**

1. **Base Commission** = (Premium Amount × Commission Rate%) + Flat Bonus
2. **Tenure Multiplier** is applied based on policy duration:
   - 5+ years: 1.2x
   - 3-5 years: 1.1x
   - 1-3 years: 1.0x
   - < 1 year: 0.95x
3. **Final Commission** = Base Commission × Tenure Multiplier

**Rule Matching:**
- The system finds the rule that best matches the policy type, premium range, and tenure range
- If multiple rules match, the one with the highest commission rate is used
- If no rule matches, a default 5% commission is applied
""")
