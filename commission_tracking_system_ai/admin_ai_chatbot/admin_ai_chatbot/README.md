# Admin AI Chatbot for Commission Tracking System

An intelligent conversational assistant for administrators to query the insurance commission tracking system using natural language.

## 🎯 Features

### Advanced NLP Capabilities
- ✅ **Intent Classification**: Automatically understands query type (analytics, counting, performance, etc.)
- ✅ **Context-Aware**: Handles follow-up questions with conversation context
- ✅ **Query Understanding**: Maps business terms to database columns intelligently
- ✅ **Natural Language Generation**: Provides clear, conversational answers without technical jargon
- ✅ **Confidence Scoring**: Shows confidence level for each answer

### Query Understanding Improvements
- **Business Term Mapping**:
  - "users" → automatically understood as "agents"
  - "earnings"/"income" → mapped to commissions
  - "sales" → mapped to policies sold
  - Partial column names accepted (e.g., "target" matches all target columns)

- **Flexible Queries**:
  - "How many users?" → "How many agents do we have?"
  - "Top sellers" → "Top performing agents by commission"
  - "Unpaid money" → "Total unpaid commissions"

### Enhanced Features
- **Query Re-ranking**: Automatically sorts results for "top/best" queries
- **Result Post-processing**: Formats data based on query intent
- **Error Recovery**: Graceful handling with helpful suggestions
- **Export Functionality**: Save conversation history
- **Live Database Stats**: Real-time metrics in sidebar
- **Example Suggestions**: Quick-start queries for common tasks

## 🏗️ Architecture

```
User Question
    ↓
Intent Classification (AGENT_INFO, ANALYTICS, COUNT, etc.)
    ↓
Context-Aware Query Refinement
    ↓
SQL Generation with Schema Understanding
    ↓
Query Validation & Safety Checks
    ↓
Database Execution
    ↓
Result Post-Processing
    ↓
Natural Language Answer Generation
    ↓
User-Friendly Response
```

## 📋 Prerequisites

- Python 3.9 or higher
- Access to the commission tracking database
- TCS GenAI Lab API access (or configure different LLM)

## 🚀 Installation

### Step 1: Extract Files

```bash
unzip admin_ai_chatbot.zip
cd admin_ai_chatbot
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Database Path

The chatbot automatically searches for the database in common locations:
- `../backend/commission_tracking.db`
- `../../backend/commission_tracking.db`
- `../commission_tracking.db`
- `./commission_tracking.db`

Or set the `DATABASE_URL` environment variable:

```bash
export DATABASE_URL="sqlite:///path/to/commission_tracking.db"
```

### Step 4: Configure LLM (Optional)

Copy the environment template:

```bash
cp .env.template .env
```

Edit `.env` if you need to change LLM settings.

### Step 5: Run the Application

```bash
streamlit run app.py --server.port 8503
```

The chatbot will be available at: `http://localhost:8503`

## 💡 Usage Guide

### Example Questions

#### Analytics & Counting
```
- How many agents do we have?
- What's the total commission earned?
- How many policies were sold?
- Count life insurance policies
```

#### Performance Queries
```
- Who are the top 5 performing agents?
- Show me agents who exceeded their target
- Which agent has the highest commission?
- What's the average commission per agent?
```

#### Specific Information
```
- Show me agents in Mumbai region
- What's the total value of unpaid commissions?
- How many health insurance policies?
- Which policy type generates most revenue?
```

#### Comparative Analysis
```
- Compare commission by policy type
- Show me region-wise agent performance
- What percentage of commissions are paid?
```

### Query Tips

1. **Be Specific**: "Top 5 agents by commission" is better than "show agents"
2. **Use Business Terms**: Say "agents" not "users", "commission" not "earnings"
3. **Follow-up Questions**: After asking about agents, you can ask "what about their targets?"
4. **Natural Language**: No need for technical terms or SQL knowledge

### Understanding Intent Classification

The system classifies queries into these intents:

- **AGENT_INFO**: Questions about agent details, contact info
- **AGENT_PERFORMANCE**: Questions about sales, targets, achievement
- **POLICY_INFO**: Questions about policies, customers
- **COMMISSION_INFO**: Questions about commissions, payments
- **ANALYTICS**: Aggregation, trends, comparisons
- **COUNT**: "How many" questions
- **TOP_PERFORMERS**: Rankings and best performers
- **GENERAL**: Greetings, general questions

## 🔒 Security Features

### SQL Injection Prevention
- ✅ Only SELECT queries allowed
- ✅ Whitelist of allowed tables
- ✅ Dangerous keyword filtering
- ✅ Query validation before execution
- ✅ Parameterized queries via SQLAlchemy

### Data Safety
- ❌ No DELETE, UPDATE, INSERT operations
- ❌ No data modification possible
- ❌ No access to system tables
- ✅ Read-only database access

## 📊 Sidebar Features

### Database Overview
Shows real-time statistics:
- Total Agents
- Total Policies
- Total Commissions
- Pending Commission Amount

### Settings
- Toggle query intent display
- Toggle confidence score display
- Toggle query suggestions
- Clear chat history
- Export conversation

### Session Statistics
- Queries asked
- Successful queries
- Success rate percentage

## 🎨 UI Features

### Professional Interface
- Clean, modern design
- Color-coded messages
- Expandable data tables
- Progress indicators
- Error handling with suggestions

### Query Suggestions
Pre-built example queries for:
- Analytics & Performance
- Specific Queries
- Common Business Questions

### Data Visualization
- Automatic table formatting
- Currency formatting
- Percentage calculations
- Expandable data preview

## 🛠️ Technical Details

### LLM Configuration
- **Model**: DeepSeek-R1 via TCS GenAI Lab
- **Temperature**: 0 (deterministic responses)
- **Timeout**: 60 seconds
- **Base URL**: https://genailab.tcs.in

### Database Support
- Primary: SQLite
- Compatible: PostgreSQL, MySQL (via DATABASE_URL)
- Connection pooling enabled
- Automatic reconnection

### Query Processing Pipeline

1. **Intent Classification**
   - Classifies query type using LLM
   - Optimizes SQL generation based on intent

2. **Context Refinement**
   - Analyzes conversation history
   - Handles follow-up questions
   - Maintains context across queries

3. **SQL Generation**
   - Uses comprehensive schema knowledge
   - Maps business terms to columns
   - Generates optimized queries
   - Returns confidence score

4. **Query Validation**
   - Security checks
   - Syntax validation
   - Enhancement (adds LIMIT for top queries)

5. **Result Processing**
   - Intent-based formatting
   - Re-ranking for top queries
   - Data type formatting

6. **Answer Generation**
   - Natural language synthesis
   - Business terminology
   - Concise responses (1-3 sentences)

## 📝 Configuration Options

### Environment Variables

```bash
# Database
DATABASE_URL=sqlite:///./commission_tracking.db

# LLM
LLM_BASE_URL=https://genailab.tcs.in
LLM_MODEL=azure_ai/genailab-maas-DeepSeek-R1
LLM_API_KEY=your-api-key-here
LLM_TEMPERATURE=0
LLM_TIMEOUT=60

# Application
APP_PORT=8503
APP_DEBUG=False
```

### Customizing the LLM

To use a different LLM (OpenAI, Azure OpenAI, etc.), modify `agent.py`:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    base_url="https://api.openai.com/v1",
    model="gpt-4",
    api_key="your-openai-api-key",
    temperature=0
)
```

## 🧪 Testing

### Test Database Connection

```python
from db_reader import check_database_connection

if check_database_connection():
    print("✓ Database connected successfully")
else:
    print("✗ Database connection failed")
```

### Test Query Execution

```python
from db_reader import run_safe_query

# Safe query
df = run_safe_query("SELECT COUNT(*) FROM agents")
print(df)

# Unsafe query (will raise error)
try:
    df = run_safe_query("DELETE FROM agents")
except ValueError as e:
    print(f"Caught error: {e}")
```

### Test Intent Classification

```python
from agent import classify_intent

intent = classify_intent("How many agents do we have?")
print(f"Intent: {intent}")  # Should be "COUNT"
```

## 🐛 Troubleshooting

### Database Not Found

**Problem**: "Database not found" error

**Solution**:
```bash
# Set explicit path
export DATABASE_URL="sqlite:////absolute/path/to/commission_tracking.db"
```

### LLM Connection Issues

**Problem**: Timeout or connection errors

**Solutions**:
1. Check API key is valid
2. Verify network connectivity
3. Increase timeout in `.env`
4. Check firewall settings

### Low Confidence Answers

**Problem**: Chatbot shows low confidence

**Reasons**:
- Ambiguous question
- Missing data in database
- Complex query requiring multiple joins

**Solutions**:
- Rephrase question more specifically
- Break complex questions into smaller parts
- Check if data exists in database

### Incorrect Results

**Problem**: Answer doesn't match expectation

**Solutions**:
1. Enable "Show Query Intent" in sidebar
2. View data details in expandable section
3. Rephrase using different business terms
4. Check database has expected data

## 📚 Advanced Usage

### Custom Prompts

Modify prompts in `agent.py` to customize behavior:

- `SQL_SYSTEM_PROMPT`: Controls SQL generation
- `ANSWER_SYSTEM_PROMPT`: Controls answer style
- `INTENT_CLASSIFIER_PROMPT`: Controls intent classification

### Adding New Intents

1. Add intent to `classify_intent()` valid intents list
2. Update `INTENT_CLASSIFIER_PROMPT` system message
3. Add handling in `post_process_results()`

### Extending Database Schema

If you add new tables:

1. Update `ALLOWED_TABLES` in `db_reader.py`
2. Update `DATABASE_SCHEMA` in `agent.py`
3. Add example queries in `get_example_queries()`

## 🔄 Integration

### Integrating with Main Application

Place this chatbot alongside the main commission system:

```
commission_tracking_system/
├── backend/
├── frontend/
├── ai_agent/
└── admin_ai_chatbot/  ← This chatbot
```

### API Integration (Future)

The chatbot can be exposed as an API:

```python
from fastapi import FastAPI
from agent import generate_sql, generate_answer
from db_reader import run_safe_query

app = FastAPI()

@app.post("/api/chat")
async def chat(question: str):
    sql, intent, confidence = generate_sql(question, [])
    df = run_safe_query(sql)
    answer = generate_answer(question, [], df, intent)
    return {"answer": answer, "confidence": confidence}
```

## 📊 Performance

### Typical Response Times

- Simple queries (count, single table): 2-4 seconds
- Complex queries (joins, aggregations): 4-8 seconds
- Very complex analytical queries: 8-15 seconds

### Optimization Tips

1. Keep conversation history limited (last 6 messages)
2. Use specific questions rather than vague ones
3. Enable database indexing on frequently queried columns
4. Use caching for repeated queries (future enhancement)

## 🎓 Best Practices

### For Users

1. Start with specific, simple questions
2. Use business terminology
3. Review data preview when available
4. Export important conversations
5. Clear history periodically

### For Administrators

1. Monitor success rates in sidebar
2. Review exported conversations for improvements
3. Update prompts based on common failures
4. Maintain database indexes
5. Back up conversation exports

## 📄 License

This chatbot is part of the Commission Tracking System project.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review example queries
3. Enable debug mode for detailed logs
4. Export and review conversation history

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Built for**: Commission Tracking System Admin Users
