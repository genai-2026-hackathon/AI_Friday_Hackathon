"""
AI Code Quality Checker Agent
Built with Anthropic Claude API and Streamlit

This agent analyzes code quality against a customizable checklist
and provides detailed observations and improvement suggestions.
"""

import streamlit as st
import os
from anthropic import Anthropic


# Page configuration
st.set_page_config(
    page_title="AI Code Quality Checker",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .checklist-item {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .pass {
        border-left-color: #28a745;
    }
    .fail {
        border-left-color: #dc3545;
    }
    .warning {
        border-left-color: #ffc107;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🤖 AI Code Quality Checker Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Powered by Anthropic Claude</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for API key
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        help="Enter your Anthropic API key. Get one at https://console.anthropic.com/",
        placeholder="sk-ant-..."
    )
    
    if not api_key:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
    
    st.markdown("---")
    st.markdown("### 📋 Default Checklist")
    st.info("""
    The default checklist includes:
    - PEP 8 compliance
    - Error handling
    - Security vulnerabilities
    - Code documentation
    - Performance optimization
    - Test coverage
    - SOLID principles
    - Database query optimization
    """)
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    This AI agent uses Claude Sonnet 4 to analyze code quality
    against a customizable checklist and provide actionable
    improvement suggestions.
    """)

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📝 Code Input")
    code_input = st.text_area(
        "Paste your code here:",
        height=400,
        placeholder="""def calculate_commission(premium, rate):
    commission = premium * rate / 100
    return commission
""",
        help="Enter the code you want to analyze"
    )

with col2:
    st.markdown("### ✅ Quality Checklist")
    checklist_input = st.text_area(
        "Quality checklist (one item per line):",
        height=400,
        value="""PEP 8 compliance
Proper error handling
Security vulnerabilities
Code documentation
Performance optimization
Test coverage
SOLID principles
Database query optimization
Type hints usage
Code modularity""",
        help="Enter checklist items, one per line"
    )

st.markdown("---")

# Analysis button
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    analyze_button = st.button("🔍 Analyze Code Quality", use_container_width=True, type="primary")

if analyze_button:
    if not api_key:
        st.error("⚠️ Please provide an Anthropic API key in the sidebar or set the ANTHROPIC_API_KEY environment variable")
    elif not code_input:
        st.error("⚠️ Please provide code to analyze")
    elif not checklist_input:
        st.error("⚠️ Please provide a quality checklist")
    else:
        # Parse checklist
        checklist_items = [item.strip() for item in checklist_input.split('\n') if item.strip()]
        
        if not checklist_items:
            st.error("⚠️ Checklist is empty")
        else:
            # Initialize Anthropic client
            try:
                client = Anthropic(api_key=api_key)
                
                # Create prompt
                prompt = f"""You are an expert code quality reviewer. Analyze the following code against each checklist item.

CODE TO ANALYZE:
```
{code_input}
```

QUALITY CHECKLIST:
{chr(10).join(f"{i+1}. {item}" for i, item in enumerate(checklist_items))}

For each checklist item, provide a detailed analysis in the following format:

## [Checklist Item Number]. [Checklist Item Name]

**Status:** [Choose one: ✓ Pass | ✗ Fail | ⚠ Warning]

**Observations:**
[Detailed observations about what you found in the code related to this checklist item. Be specific and reference actual code snippets where relevant.]

**Suggestions:**
[If there are issues or room for improvement, provide specific, actionable suggestions. If the code passes, you can skip this or mention best practices to maintain quality.]

---

Analyze thoroughly and provide constructive feedback. Be specific with code examples and suggestions."""

                # Call Claude API
                with st.spinner("🤖 Analyzing code with Claude AI..."):
                    message = client.messages.create(
                        model="claude-sonnet-4-20250514",
                        max_tokens=8000,
                        temperature=0.3,
                        messages=[
                            {"role": "user", "content": prompt}
                        ]
                    )
                    
                    analysis_result = message.content[0].text
                
                # Display results
                st.markdown("---")
                st.markdown("## 📊 Analysis Results")
                st.markdown("---")
                
                # Display the analysis
                st.markdown(analysis_result)
                
                # Summary statistics
                st.markdown("---")
                st.markdown("### 📈 Summary")
                
                col1, col2, col3 = st.columns(3)
                
                pass_count = analysis_result.count("✓ Pass")
                fail_count = analysis_result.count("✗ Fail")
                warning_count = analysis_result.count("⚠ Warning")
                
                with col1:
                    st.metric("✅ Passed", pass_count)
                
                with col2:
                    st.metric("⚠️ Warnings", warning_count)
                
                with col3:
                    st.metric("❌ Failed", fail_count)
                
                # Overall quality score
                total_checks = len(checklist_items)
                if total_checks > 0:
                    quality_score = ((pass_count + (warning_count * 0.5)) / total_checks) * 100
                    st.progress(quality_score / 100)
                    st.markdown(f"**Overall Quality Score:** {quality_score:.1f}%")
                
                # Download report button
                st.markdown("---")
                st.download_button(
                    label="📥 Download Analysis Report",
                    data=f"""# Code Quality Analysis Report

## Code Analyzed:
```
{code_input}
```

## Checklist Used:
{chr(10).join(f"{i+1}. {item}" for i, item in enumerate(checklist_items))}

## Analysis Results:

{analysis_result}

## Summary:
- Passed: {pass_count}
- Warnings: {warning_count}
- Failed: {fail_count}
- Overall Quality Score: {quality_score:.1f}%

---
Generated by AI Code Quality Checker Agent
Powered by Anthropic Claude
""",
                    file_name="code_quality_report.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.info("💡 Make sure your API key is valid and you have sufficient credits")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    Built with ❤️ using <strong>Streamlit</strong> and <strong>Anthropic Claude</strong><br>
    Part of the Agent Commission Tracking System
</div>
""", unsafe_allow_html=True)
