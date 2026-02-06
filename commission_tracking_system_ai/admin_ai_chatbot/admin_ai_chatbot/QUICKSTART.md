# Quick Start Guide - Admin AI Chatbot

## 🚀 Getting Started in 3 Steps

### Step 1: Install

```bash
cd admin_ai_chatbot
pip install -r requirements.txt
```

### Step 2: Run

```bash
streamlit run app.py
```

or use the startup script:

```bash
./start.sh
```

### Step 3: Ask Questions!

Open your browser to `http://localhost:8503` and start asking questions in natural language.

---

## 📝 Example Conversations

### Example 1: Basic Count

**You**: How many agents do we have?

**Bot**: We currently have 12 agents in the system.

---

### Example 2: Top Performers

**You**: Who are the top 5 performing agents?

**Bot**: The top 5 performing agents by commission are: Sarah Johnson ($45,320), Michael Chen ($42,150), Priya Sharma ($38,900), David Kim ($35,670), and Lisa Anderson ($33,450).

---

### Example 3: Analytics

**You**: What's the total value of unpaid commissions?

**Bot**: The total unpaid commission amount is $127,850.

---

### Example 4: Filtering

**You**: Show me agents in the Mumbai region

**Bot**: There are 4 agents in the Mumbai region: Priya Sharma, Rahul Verma, Anjali Patel, and Vikram Singh.

---

### Example 5: Follow-up Questions

**You**: Who is the top performer?

**Bot**: Sarah Johnson is the top performer with $45,320 in total commission.

**You**: What about her target achievement?

**Bot**: Sarah Johnson has achieved 145% of her monthly target.

---

## 💡 Query Types Supported

### Counting
- "How many agents/policies/commissions?"
- "Count life insurance policies"
- "Total number of agents in Mumbai"

### Rankings
- "Top 10 agents by commission"
- "Best performing region"
- "Highest earning agent"

### Aggregations
- "Total commission earned"
- "Average commission per agent"
- "Sum of unpaid commissions"

### Filtering
- "Agents in Mumbai region"
- "Life insurance policies"
- "Unpaid commissions"

### Comparisons
- "Compare regions by sales"
- "Which policy type is most profitable?"
- "Agent performance vs targets"

---

## 🎯 Tips for Best Results

### ✅ Do This

- ✅ Be specific: "Top 5 agents by commission in Q1"
- ✅ Use business terms: "agents", "commissions", "policies"
- ✅ Ask follow-up questions
- ✅ Check the data preview if shown

### ❌ Avoid This

- ❌ Vague questions: "show me data"
- ❌ Technical terms: "SELECT * FROM users"
- ❌ Multiple questions at once
- ❌ Expecting predictions (only historical data)

---

## 🔧 Troubleshooting

### "Database not found"

Set the database path:
```bash
export DATABASE_URL="sqlite:///path/to/commission_tracking.db"
```

### "Low confidence warning"

- Rephrase your question
- Be more specific
- Break complex questions into parts

### No results returned

- Check if data exists in database
- Try a simpler query first
- Use example suggestions

---

## 📊 Understanding the Interface

### Sidebar

**Database Overview**
- Real-time statistics
- Total agents, policies, commissions
- Pending amount

**Settings**
- Show intent classification
- Show confidence scores
- Toggle suggestions

**Session Stats**
- Queries asked
- Success rate

### Main Chat

**Query Suggestions** (on first load)
- Pre-built example questions
- Click to use

**Chat History**
- Your questions
- Bot answers
- Data previews

**Input Box**
- Type natural language questions
- Press Enter to send

---

## 🎨 Features Overview

| Feature | Description |
|---------|-------------|
| **Intent Classification** | Understands query type automatically |
| **Context Awareness** | Remembers previous questions |
| **Business Term Mapping** | "users" → "agents" automatically |
| **Confidence Scoring** | Shows answer reliability |
| **Data Preview** | Expandable table for results |
| **Export Chat** | Save conversation history |
| **Example Queries** | Quick-start suggestions |
| **Error Recovery** | Helpful suggestions on errors |

---

## 🔒 Security

- ✅ Read-only database access
- ✅ No data modification possible
- ✅ SQL injection prevention
- ✅ Query validation
- ✅ Whitelisted tables only

---

## 📞 Getting Help

1. Click example suggestions
2. Check the help expander at bottom
3. Review README.md for details
4. Export chat for review

---

**Version**: 1.0.0  
**For**: Commission Tracking System Administrators
