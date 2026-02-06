# Configuration Guide

## Environment Variables

### Database Configuration

```bash
# SQLite (default)
DATABASE_URL=sqlite:///./commission_tracking.db

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/commission_db

# MySQL
DATABASE_URL=mysql://user:password@localhost:3306/commission_db
```

### LLM Configuration

#### TCS GenAI Lab (default)
```bash
LLM_BASE_URL=https://genailab.tcs.in
LLM_MODEL=azure_ai/genailab-maas-DeepSeek-R1
LLM_API_KEY=sk-XYmmCgTM4gOP9PCibcbVXQ
```

#### OpenAI
Modify `agent.py`:
```python
llm = ChatOpenAI(
    base_url="https://api.openai.com/v1",
    model="gpt-4",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0
)
```

#### Azure OpenAI
```python
llm = ChatOpenAI(
    base_url="https://your-resource.openai.azure.com/",
    model="gpt-4",
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    temperature=0
)
```

## Customizing Prompts

### SQL Generation Prompt

Location: `agent.py` - `SQL_SYSTEM_PROMPT`

**What to customize:**
- Add/remove tables from schema
- Adjust query patterns
- Modify validation rules

**Example:**
```python
SQL_SYSTEM_PROMPT = """
You are an expert SQL generator.

Additional tables:
- custom_table(id, name, value)

Additional rules:
- Always use LEFT JOIN for optional relationships
- Prefer aggregations over row-by-row queries
"""
```

### Answer Generation Prompt

Location: `agent.py` - `ANSWER_SYSTEM_PROMPT`

**What to customize:**
- Answer style (formal/casual)
- Number formatting
- Response length

**Example:**
```python
ANSWER_SYSTEM_PROMPT = """
You are a formal business analyst.

Guidelines:
- Always use formal language
- Include exact numbers with 4 decimal places
- Provide detailed explanations (3-5 sentences)
"""
```

### Intent Classification

Location: `agent.py` - `INTENT_CLASSIFIER_PROMPT`

**Adding new intents:**
```python
INTENT_CLASSIFIER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Classify into these intents:
    ...existing intents...
    9. FORECASTING: Questions about predictions
    10. COMPARISON: Questions comparing entities
    """),
    ("human", "Query: {question}")
])
```

## UI Customization

### Streamlit Theme

Create `.streamlit/config.toml`:
```toml
[theme]
primaryColor="#1f77b4"
backgroundColor="#ffffff"
secondaryBackgroundColor="#f0f2f6"
textColor="#262730"
font="sans serif"
```

### Page Layout

In `app.py`, modify:
```python
st.set_page_config(
    page_title="Your Custom Title",
    page_icon="🎯",  # Change icon
    layout="wide",   # or "centered"
)
```

### Custom CSS

In `app.py`, add to the markdown section:
```python
st.markdown("""
    <style>
    /* Your custom CSS */
    .stChatMessage {
        background-color: #your-color;
    }
    </style>
""", unsafe_allow_html=True)
```

## Database Settings

### Connection Pooling

In `db_reader.py`:
```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,          # Number of connections
    max_overflow=10,      # Extra connections
    pool_timeout=30       # Timeout in seconds
)
```

### Query Timeout

```python
def run_safe_query(sql: str, timeout: int = 30) -> pd.DataFrame:
    with engine.connect() as conn:
        # Set query timeout
        conn.execute(text(f"PRAGMA busy_timeout = {timeout * 1000}"))
        return pd.read_sql(text(sql), conn)
```

## Security Configuration

### Allowed Tables

In `db_reader.py`:
```python
ALLOWED_TABLES = {
    "agents",
    "policies",
    "commissions",
    # Add your custom tables
    "custom_table1",
    "custom_table2"
}
```

### Query Restrictions

```python
def validate_sql(sql: str) -> bool:
    # Add custom restrictions
    if "sensitive_table" in sql.lower():
        raise ValueError("Access to sensitive_table is restricted")
    
    # Limit result size
    if "LIMIT" not in sql.upper():
        sql = sql.rstrip(';') + " LIMIT 1000"
    
    return True
```

## Performance Tuning

### Cache Results

Add caching to frequently asked questions:
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_query(sql: str):
    return run_safe_query(sql)
```

### Limit Context Window

In `agent.py`:
```python
# Use only last N messages
history_text = ""
for msg in chat_history[-4:]:  # Change 4 to your preference
    history_text += f"{msg['role']}: {msg['content']}\n"
```

### Database Indexing

For better performance, add indexes:
```sql
CREATE INDEX idx_agent_region ON agents(region);
CREATE INDEX idx_policy_type ON policies(policy_type);
CREATE INDEX idx_commission_paid ON commissions(is_paid);
```

## Logging Configuration

### Enable Debug Logs

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='chatbot.log'
)

logger = logging.getLogger(__name__)
```

### Log Queries

```python
def run_safe_query(sql: str) -> pd.DataFrame:
    logger.info(f"Executing query: {sql}")
    try:
        result = pd.read_sql(text(sql), conn)
        logger.info(f"Query returned {len(result)} rows")
        return result
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise
```

## Advanced Features

### Multi-Language Support

Add language detection and translation:
```python
from langdetect import detect

def detect_language(question: str) -> str:
    return detect(question)

def translate_to_english(question: str, lang: str) -> str:
    # Use translation API
    pass
```

### Query History

Store queries for analysis:
```python
import sqlite3

def save_query_history(question, sql, intent, confidence):
    conn = sqlite3.connect('query_history.db')
    conn.execute("""
        INSERT INTO queries (question, sql, intent, confidence, timestamp)
        VALUES (?, ?, ?, ?, datetime('now'))
    """, (question, sql, intent, confidence))
    conn.commit()
    conn.close()
```

### Auto-Suggestions

Based on query history:
```python
def get_popular_queries():
    # Return most common queries
    conn = sqlite3.connect('query_history.db')
    result = conn.execute("""
        SELECT question, COUNT(*) as freq
        FROM queries
        GROUP BY question
        ORDER BY freq DESC
        LIMIT 10
    """).fetchall()
    conn.close()
    return [r[0] for r in result]
```

## Deployment

### Docker Configuration

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8503

CMD ["streamlit", "run", "app.py", "--server.port=8503", "--server.address=0.0.0.0"]
```

### Docker Compose

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  chatbot:
    build: .
    ports:
      - "8503:8503"
    environment:
      - DATABASE_URL=sqlite:///./commission_tracking.db
    volumes:
      - ./commission_tracking.db:/app/commission_tracking.db
```

### Systemd Service

Create `/etc/systemd/system/admin-chatbot.service`:
```ini
[Unit]
Description=Admin AI Chatbot
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/admin_ai_chatbot
ExecStart=/usr/bin/streamlit run app.py --server.port=8503
Restart=always

[Install]
WantedBy=multi-user.target
```

## Monitoring

### Health Check Endpoint

Add to `app.py`:
```python
from streamlit.web.server.websocket_headers import _get_websocket_headers

def health_check():
    return {
        "status": "healthy",
        "database": check_database_connection(),
        "timestamp": datetime.now().isoformat()
    }
```

### Metrics Collection

```python
import time

class MetricsCollector:
    def __init__(self):
        self.query_times = []
        self.error_count = 0
        self.success_count = 0
    
    def record_query(self, duration, success):
        self.query_times.append(duration)
        if success:
            self.success_count += 1
        else:
            self.error_count += 1
    
    def get_stats(self):
        return {
            "avg_query_time": sum(self.query_times) / len(self.query_times),
            "success_rate": self.success_count / (self.success_count + self.error_count),
            "total_queries": len(self.query_times)
        }
```

---

**For more configuration options, see the main README.md**
