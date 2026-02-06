"""
Enhanced AI Agent for Commission Tracking System
- Improved prompts with context understanding
- Query intent classification
- Result re-ranking and filtering
- Natural language generation
"""

import json
import re
from typing import Dict, List, Tuple
import httpx
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# -------------------------------------------------
# Enterprise HTTP client configuration
# -------------------------------------------------
http_client = httpx.Client(verify=False, timeout=60)

llm = ChatOpenAI(
    base_url="https://genailab.tcs.in",
    model="azure_ai/genailab-maas-DeepSeek-R1",
    api_key="sk-XYmmCgTM4gOP9PCibcbVXQ",
    http_client=http_client,
    temperature=0
)


# -------------------------------------------------
# Database Schema & Metadata
# -------------------------------------------------
DATABASE_SCHEMA = """
## Database Tables and Columns

### agents
- id: Unique agent identifier (INTEGER)
- user_id: Link to user account (INTEGER)
- name: Agent full name (TEXT)
- region: Geographic region (TEXT)
- phone: Contact number (TEXT)
- address: Full address (TEXT)
- monthly_target: Monthly sales target in currency (REAL)
- quarterly_target: Quarterly sales target in currency (REAL)
- annual_target: Annual sales target in currency (REAL)
- hire_date: Date when agent was hired (TIMESTAMP)
- created_at: Record creation timestamp (TIMESTAMP)

### policies
- id: Unique policy identifier (INTEGER)
- policy_number: Unique policy number (TEXT)
- agent_id: Agent who sold the policy (INTEGER, FK to agents.id)
- policy_type: Type of insurance (TEXT: 'life', 'health', 'vehicle', 'property')
- customer_name: Customer full name (TEXT)
- customer_email: Customer email (TEXT)
- customer_phone: Customer phone (TEXT)
- premium_amount: Premium amount in currency (REAL)
- tenure_months: Policy duration in months (INTEGER)
- issue_date: Date policy was issued (TIMESTAMP)
- maturity_date: Date policy matures (TIMESTAMP)
- created_at: Record creation timestamp (TIMESTAMP)

### commissions
- id: Unique commission identifier (INTEGER)
- agent_id: Agent earning the commission (INTEGER, FK to agents.id)
- policy_id: Associated policy (INTEGER, FK to policies.id)
- commission_amount: Commission earned in currency (REAL)
- commission_rate_applied: Rate percentage used (REAL)
- flat_bonus_applied: Flat bonus amount (REAL)
- tenure_multiplier: Multiplier based on tenure (REAL)
- calculation_date: When commission was calculated (TIMESTAMP)
- rule_applied: Name of commission rule used (TEXT)
- is_paid: Payment status (BOOLEAN: 0=unpaid, 1=paid)
- payment_date: Date commission was paid (TIMESTAMP)
- payment_reference: Payment reference number (TEXT)
- created_at: Record creation timestamp (TIMESTAMP)

### commission_rules
- id: Unique rule identifier (INTEGER)
- rule_name: Descriptive rule name (TEXT)
- policy_type: Type of policy this rule applies to (TEXT)
- min_premium: Minimum premium for rule (REAL)
- max_premium: Maximum premium for rule (REAL, NULL=unlimited)
- min_tenure: Minimum tenure in months (INTEGER)
- max_tenure: Maximum tenure in months (INTEGER, NULL=unlimited)
- commission_rate: Commission percentage (REAL)
- flat_bonus: Flat bonus amount (REAL)
- effective_from: Rule effective start date (TIMESTAMP)
- effective_to: Rule effective end date (TIMESTAMP, NULL=active)
- is_active: Whether rule is currently active (BOOLEAN)
- created_at: Record creation timestamp (TIMESTAMP)

### users
- id: Unique user identifier (INTEGER)
- username: Login username (TEXT)
- email: User email address (TEXT)
- password_hash: Hashed password (TEXT)
- role: User role (TEXT: 'admin' or 'agent')
- is_active: Account status (BOOLEAN)
- created_at: Account creation timestamp (TIMESTAMP)

## Business Terms Mapping
- "users" typically means "agents" in business context
- "sales" refers to policies sold
- "earnings" or "income" refers to commissions
- "targets" can be monthly, quarterly, or annual
- "performance" relates to sales vs targets
- "outstanding" or "pending" means unpaid commissions
"""


# -------------------------------------------------
# Query Intent Classification
# -------------------------------------------------
INTENT_CLASSIFIER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a query intent classifier for an insurance commission system.

Classify the user's query into ONE of these intents:
1. AGENT_INFO: Questions about specific agents, their details, contact info
2. AGENT_PERFORMANCE: Questions about agent sales, targets, achievement
3. POLICY_INFO: Questions about policies, customers, policy details
4. COMMISSION_INFO: Questions about commissions, earnings, payments
5. ANALYTICS: Questions requiring aggregation, trends, comparisons
6. COUNT: Questions asking "how many" or counting records
7. TOP_PERFORMERS: Questions about best/top/highest performing agents
8. GENERAL: General questions or greetings

Return ONLY the intent name, nothing else."""),
    ("human", "Query: {question}")
])


def classify_intent(question: str) -> str:
    """Classify the user's query intent"""
    try:
        chain = INTENT_CLASSIFIER_PROMPT | llm
        response = chain.invoke({"question": question})
        intent = response.content.strip().upper()
        
        valid_intents = [
            "AGENT_INFO", "AGENT_PERFORMANCE", "POLICY_INFO", 
            "COMMISSION_INFO", "ANALYTICS", "COUNT", 
            "TOP_PERFORMERS", "GENERAL"
        ]
        
        return intent if intent in valid_intents else "GENERAL"
    except:
        return "GENERAL"


# -------------------------------------------------
# Enhanced SQL Generation with Context
# -------------------------------------------------
SQL_SYSTEM_PROMPT = """You are an expert SQL generator for an insurance commission tracking system.

{schema}

## Important Rules:
1. Generate ONLY valid SQLite SELECT queries
2. NEVER use DELETE, UPDATE, INSERT, DROP, or ALTER
3. When user says "users", they mean "agents" table
4. When user asks for "earnings" or "income", query commissions table
5. When user asks "how many", use COUNT(*)
6. Always use proper JOINs when relating tables
7. Use meaningful column aliases for clarity
8. Handle NULL values appropriately
9. Use aggregate functions (SUM, AVG, COUNT) for analytics
10. For "top" or "best" queries, use ORDER BY and LIMIT

## Column Name Flexibility:
- Accept partial column names (e.g., "target" → monthly_target, quarterly_target, annual_target)
- Map business terms to database columns
- Handle synonyms (e.g., "sold policies" = COUNT(policies))

## Common Query Patterns:

**Count agents:**
SELECT COUNT(*) as count FROM agents

**Agent performance:**
SELECT a.name, COUNT(p.id) as policies_sold, SUM(c.commission_amount) as total_commission
FROM agents a
LEFT JOIN policies p ON a.id = p.agent_id
LEFT JOIN commissions c ON a.id = c.agent_id
GROUP BY a.id, a.name

**Top performers:**
SELECT a.name, SUM(c.commission_amount) as total_earned
FROM agents a
JOIN commissions c ON a.id = c.agent_id
GROUP BY a.id, a.name
ORDER BY total_earned DESC
LIMIT 5

**Unpaid commissions:**
SELECT SUM(commission_amount) as unpaid_total
FROM commissions
WHERE is_paid = 0

Return ONLY valid JSON with this structure:
{{
  "sql": "SELECT ... statement here",
  "confidence": 0.95,
  "requires_post_processing": false
}}
"""

SQL_GENERATION_PROMPT = """
Conversation history:
{history}

Current question:
{question}

Intent classification: {intent}

Generate the most accurate SQL query to answer this question.
Consider the conversation context and user's intent.

Return JSON only:
{{
  "sql": "...",
  "confidence": 0.0-1.0,
  "requires_post_processing": false
}}
"""

sql_prompt = ChatPromptTemplate.from_messages([
    ("system", SQL_SYSTEM_PROMPT),
    ("human", SQL_GENERATION_PROMPT)
])


# -------------------------------------------------
# Query Validation and Enhancement
# -------------------------------------------------
def validate_and_enhance_sql(sql: str, question: str) -> str:
    """Validate and enhance the generated SQL query"""
    
    # Remove any markdown formatting
    sql = sql.strip()
    if sql.startswith("```"):
        sql = re.sub(r'```sql\n?|```\n?', '', sql).strip()
    
    # Ensure it's a SELECT query
    if not sql.upper().strip().startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed")
    
    # Check for dangerous keywords
    dangerous_keywords = ["DELETE", "UPDATE", "INSERT", "DROP", "ALTER", "TRUNCATE", "EXEC"]
    sql_upper = sql.upper()
    for keyword in dangerous_keywords:
        if keyword in sql_upper:
            raise ValueError(f"Dangerous SQL keyword detected: {keyword}")
    
    # Add LIMIT if asking for top/best and no LIMIT exists
    if any(word in question.lower() for word in ["top", "best", "highest", "lowest"]):
        if "LIMIT" not in sql_upper and "top" in question.lower():
            # Extract number from question
            numbers = re.findall(r'\d+', question)
            limit = numbers[0] if numbers else "10"
            sql = sql.rstrip(';') + f" LIMIT {limit}"
    
    return sql


# -------------------------------------------------
# Natural Language Answer Generation
# -------------------------------------------------
ANSWER_SYSTEM_PROMPT = """You are a business intelligence assistant for an insurance company's commission tracking system.

Your role is to:
1. Provide clear, concise answers in natural business language
2. NEVER mention SQL, queries, databases, or technical terms
3. Use business terminology (agents, policies, commissions, targets)
4. Format numbers properly (currency with commas, percentages)
5. Be conversational and helpful
6. If data is empty, explain there are no results
7. Always answer in 1-3 sentences maximum

Guidelines:
- For counts: "There are X agents/policies/commissions"
- For money: "Total commission is $X,XXX.XX" or "The agent earned $X,XXX"
- For comparisons: "Agent X is the top performer with $X,XXX in commissions"
- For percentages: "The target achievement is XX%"
- For empty results: "There are currently no [agents/policies/etc.] matching that criteria"
"""

ANSWER_GENERATION_PROMPT = """
Conversation history:
{history}

User's question:
{question}

Database results:
{result}

Query intent: {intent}

Provide a clear, natural language answer that directly addresses the user's question.
Remember:
- Be conversational and professional
- Use business language, not technical terms
- Format numbers appropriately
- Keep it concise (1-3 sentences)
- If results are empty, explain politely

Your answer:"""

answer_prompt = ChatPromptTemplate.from_messages([
    ("system", ANSWER_SYSTEM_PROMPT),
    ("human", ANSWER_GENERATION_PROMPT)
])


# -------------------------------------------------
# Result Post-Processing
# -------------------------------------------------
def post_process_results(df, intent: str, question: str):
    """Post-process database results based on intent"""
    
    if df.empty:
        return df
    
    # For COUNT queries, ensure single value
    if intent == "COUNT" and len(df.columns) == 1:
        return df
    
    # For TOP_PERFORMERS, ensure sorted by appropriate column
    if intent == "TOP_PERFORMERS":
        # Find the numeric column (likely commission/sales)
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        if len(numeric_cols) > 0:
            df = df.nlargest(10, numeric_cols[-1])
    
    return df


# -------------------------------------------------
# Main Public Functions
# -------------------------------------------------
def generate_sql(question: str, chat_history: list) -> Tuple[str, str, float]:
    """
    Generate SQL query from natural language question
    
    Returns:
        Tuple[str, str, float]: (sql_query, intent, confidence)
    """
    
    # Classify intent
    intent = classify_intent(question)
    
    # Build history text
    history_text = ""
    for msg in chat_history[-6:]:  # Last 6 messages for context
        history_text += f"{msg['role'].capitalize()}: {msg['content']}\n"
    
    # Generate SQL
    chain = sql_prompt | llm
    response = chain.invoke({
        "schema": DATABASE_SCHEMA,
        "history": history_text,
        "question": question,
        "intent": intent
    })
    
    content = response.content.strip()
    
    # Extract JSON
    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            result = json.loads(content[start:end])
            sql = result.get("sql", "")
            confidence = result.get("confidence", 0.7)
        else:
            # Fallback: treat entire response as SQL
            sql = content
            confidence = 0.5
    except json.JSONDecodeError:
        # Fallback: treat entire response as SQL
        sql = content
        confidence = 0.5
    
    # Validate and enhance
    sql = validate_and_enhance_sql(sql, question)
    
    return sql, intent, confidence


def generate_answer(question: str, chat_history: list, df, intent: str) -> str:
    """
    Generate natural language answer from database results
    
    Args:
        question: User's question
        chat_history: Conversation history
        df: Pandas DataFrame with results
        intent: Classified intent
    
    Returns:
        str: Natural language answer
    """
    
    # Build history text (last 4 messages)
    history_text = ""
    for msg in chat_history[-4:]:
        history_text += f"{msg['role'].capitalize()}: {msg['content']}\n"
    
    # Post-process results
    df = post_process_results(df, intent, question)
    
    # Format results for LLM
    if df.empty:
        result_text = "No data found."
    elif len(df) == 1 and len(df.columns) == 1:
        # Single value result
        result_text = f"Result: {df.iloc[0, 0]}"
    elif len(df) <= 10:
        # Small result set - show as table
        result_text = df.to_string(index=False)
    else:
        # Large result set - summarize
        result_text = f"Total rows: {len(df)}\n"
        result_text += df.head(10).to_string(index=False)
        result_text += f"\n... and {len(df) - 10} more rows"
    
    # Generate answer
    chain = answer_prompt | llm
    response = chain.invoke({
        "history": history_text,
        "question": question,
        "result": result_text,
        "intent": intent
    })
    
    answer = response.content.strip()
    
    # Post-process answer
    answer = clean_answer(answer)
    
    return answer


def clean_answer(answer: str) -> str:
    """Clean up the generated answer"""
    
    # Remove any SQL mentions
    answer = re.sub(r'(?i)(sql|query|database|table|select|from|where)', '', answer)
    
    # Remove extra whitespace
    answer = ' '.join(answer.split())
    
    # Ensure it ends with punctuation
    if answer and answer[-1] not in '.!?':
        answer += '.'
    
    # Capitalize first letter
    if answer:
        answer = answer[0].upper() + answer[1:]
    
    return answer


# -------------------------------------------------
# Context-Aware Query Refinement
# -------------------------------------------------
def refine_query_with_context(question: str, chat_history: list) -> str:
    """
    Refine the query based on conversation context
    Handles follow-up questions like "what about their commissions?"
    """
    
    if not chat_history:
        return question
    
    # Check if this is a follow-up question
    follow_up_indicators = ["what about", "how about", "and their", "what's their", "show me their"]
    
    is_follow_up = any(indicator in question.lower() for indicator in follow_up_indicators)
    
    if is_follow_up and len(chat_history) >= 2:
        # Get context from previous question
        prev_question = next(
            (msg["content"] for msg in reversed(chat_history[:-1]) if msg["role"] == "user"),
            None
        )
        
        if prev_question:
            refined_question = f"Based on the previous question about '{prev_question}', {question}"
            return refined_question
    
    return question
