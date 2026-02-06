"""
AI Agent Component for Commission Tracking System
Renamed from agent.py to ai_agent.py to avoid naming conflicts
"""

import json
import re
from typing import Dict, List, Tuple
import httpx
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Enterprise HTTP client
http_client = httpx.Client(verify=False, timeout=60)

llm = ChatOpenAI(
    base_url="https://genailab.tcs.in",
    model="azure_ai/genailab-maas-DeepSeek-R1",
    api_key="sk-XYmmCgTM4gOP9PCibcbVXQ",
    http_client=http_client,
    temperature=0
)

# Database Schema
DATABASE_SCHEMA = """
## Database Tables

### agents
- id, user_id, name, region, phone, address
- monthly_target, quarterly_target, annual_target
- hire_date, created_at

### policies  
- id, policy_number, agent_id, policy_type
- customer_name, customer_email, customer_phone
- premium_amount, tenure_months
- issue_date, maturity_date

### commissions
- id, agent_id, policy_id
- commission_amount, commission_rate_applied
- flat_bonus_applied, tenure_multiplier
- is_paid, payment_date, payment_reference

### commission_rules
- id, rule_name, policy_type
- min_premium, max_premium
- min_tenure, max_tenure
- commission_rate, flat_bonus, is_active

### users
- id, username, email, role (admin/agent), is_active

## Business Term Mapping
- "users" = "agents"
- "sales" = policies sold
- "earnings" = commissions
"""

# Intent Classification
INTENT_CLASSIFIER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Classify query intent into ONE of:
AGENT_INFO, AGENT_PERFORMANCE, POLICY_INFO, COMMISSION_INFO, 
ANALYTICS, COUNT, TOP_PERFORMERS, GENERAL

Return ONLY the intent name."""),
    ("human", "Query: {question}")
])

def classify_intent(question: str) -> str:
    try:
        chain = INTENT_CLASSIFIER_PROMPT | llm
        response = chain.invoke({"question": question})
        intent = response.content.strip().upper()
        
        valid = ["AGENT_INFO", "AGENT_PERFORMANCE", "POLICY_INFO", 
                "COMMISSION_INFO", "ANALYTICS", "COUNT", "TOP_PERFORMERS", "GENERAL"]
        
        return intent if intent in valid else "GENERAL"
    except:
        return "GENERAL"

# SQL Generation
SQL_SYSTEM_PROMPT = """You are an expert SQL generator for insurance commission system.

{schema}

RULES:
1. Generate ONLY SQLite SELECT queries
2. When user says "users", query "agents" table
3. When user asks "earnings", query commissions
4. Use COUNT(*) for "how many" questions
5. Use JOINs properly
6. Handle NULL values
7. Use aggregates (SUM, AVG, COUNT)
8. For "top" queries, use ORDER BY and LIMIT

Return JSON:
{{"sql": "...", "confidence": 0.95}}
"""

SQL_GENERATION_PROMPT = """
History: {history}
Question: {question}
Intent: {intent}

Generate accurate SQL query.
Return JSON only: {{"sql": "...", "confidence": 0.0-1.0}}
"""

sql_prompt = ChatPromptTemplate.from_messages([
    ("system", SQL_SYSTEM_PROMPT),
    ("human", SQL_GENERATION_PROMPT)
])

def validate_and_enhance_sql(sql: str, question: str) -> str:
    sql = sql.strip()
    if sql.startswith("```"):
        sql = re.sub(r'```sql\n?|```\n?', '', sql).strip()
    
    if not sql.upper().strip().startswith("SELECT"):
        raise ValueError("Only SELECT queries allowed")
    
    dangerous = ["DELETE", "UPDATE", "INSERT", "DROP", "ALTER", "TRUNCATE"]
    sql_upper = sql.upper()
    for keyword in dangerous:
        if keyword in sql_upper:
            raise ValueError(f"Unsafe SQL: {keyword}")
    
    # Add LIMIT for top queries
    if any(word in question.lower() for word in ["top", "best", "highest"]):
        if "LIMIT" not in sql_upper:
            numbers = re.findall(r'\d+', question)
            limit = numbers[0] if numbers else "10"
            sql = sql.rstrip(';') + f" LIMIT {limit}"
    
    return sql

def generate_sql(question: str, chat_history: list) -> Tuple[str, str, float]:
    intent = classify_intent(question)
    
    history_text = ""
    for msg in chat_history[-6:]:
        history_text += f"{msg['role'].capitalize()}: {msg['content']}\n"
    
    chain = sql_prompt | llm
    response = chain.invoke({
        "schema": DATABASE_SCHEMA,
        "history": history_text,
        "question": question,
        "intent": intent
    })
    
    content = response.content.strip()
    
    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            result = json.loads(content[start:end])
            sql = result.get("sql", "")
            confidence = result.get("confidence", 0.7)
        else:
            sql = content
            confidence = 0.5
    except:
        sql = content
        confidence = 0.5
    
    sql = validate_and_enhance_sql(sql, question)
    
    return sql, intent, confidence

# Answer Generation
ANSWER_SYSTEM_PROMPT = """You are a business intelligence assistant.

Provide clear answers in natural business language.
NEVER mention SQL, queries, or databases.
Use business terms: agents, policies, commissions, targets.
Format numbers: currency with commas, percentages.
Keep answers 1-3 sentences.
"""

ANSWER_PROMPT = """
History: {history}
Question: {question}
Results: {result}
Intent: {intent}

Provide clear, natural language answer.
"""

answer_prompt = ChatPromptTemplate.from_messages([
    ("system", ANSWER_SYSTEM_PROMPT),
    ("human", ANSWER_PROMPT)
])

def post_process_results(df, intent: str, question: str):
    if df.empty:
        return df
    
    if intent == "TOP_PERFORMERS":
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        if len(numeric_cols) > 0:
            df = df.nlargest(10, numeric_cols[-1])
    
    return df

def generate_answer(question: str, chat_history: list, df, intent: str) -> str:
    history_text = ""
    for msg in chat_history[-4:]:
        history_text += f"{msg['role'].capitalize()}: {msg['content']}\n"
    
    df = post_process_results(df, intent, question)
    
    if df.empty:
        result_text = "No data found."
    elif len(df) == 1 and len(df.columns) == 1:
        result_text = f"Result: {df.iloc[0, 0]}"
    elif len(df) <= 10:
        result_text = df.to_string(index=False)
    else:
        result_text = f"Total rows: {len(df)}\n{df.head(10).to_string(index=False)}\n... and {len(df) - 10} more"
    
    chain = answer_prompt | llm
    response = chain.invoke({
        "history": history_text,
        "question": question,
        "result": result_text,
        "intent": intent
    })
    
    answer = response.content.strip()
    answer = clean_answer(answer)
    
    return answer

def clean_answer(answer: str) -> str:
    answer = re.sub(r'(?i)(sql|query|database|table|select|from|where)', '', answer)
    answer = ' '.join(answer.split())
    
    if answer and answer[-1] not in '.!?':
        answer += '.'
    
    if answer:
        answer = answer[0].upper() + answer[1:]
    
    return answer

def refine_query_with_context(question: str, chat_history: list) -> str:
    if not chat_history:
        return question
    
    follow_up = ["what about", "how about", "and their", "what's their", "show me their"]
    is_follow_up = any(indicator in question.lower() for indicator in follow_up)
    
    if is_follow_up and len(chat_history) >= 2:
        prev_question = next(
            (msg["content"] for msg in reversed(chat_history[:-1]) if msg["role"] == "user"),
            None
        )
        
        if prev_question:
            return f"Based on '{prev_question}', {question}"
    
    return question
