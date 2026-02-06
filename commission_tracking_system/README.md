# Agent Performance & Commission Tracking System

A comprehensive, production-ready system for managing insurance agent performance, policy tracking, and automated commission calculations with rule-based engine.

## 🎯 Project Overview

This system provides a centralized platform for insurance companies to:
- Track agent sales performance and KPIs
- Automate commission calculations based on configurable rules
- Manage policies and agent profiles
- Generate audit reports and analytics
- Ensure transparency in commission payouts

## 🏗️ Architecture

**System Type:** Rule-Based System with AI Enhancement

**Technology Stack:**
- **Backend:** FastAPI (Python), SQLAlchemy ORM, SQLite/PostgreSQL
- **Frontend:** Streamlit (Multi-page application)
- **AI Agent:** Anthropic Claude API for code quality checking
- **Authentication:** JWT tokens with role-based access control

## 📁 Project Structure

```
commission_tracking_system/
├── backend/                    # FastAPI backend application
│   ├── app/
│   │   ├── main.py            # Main FastAPI application
│   │   ├── database.py        # Database configuration
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── crud.py            # Database operations
│   │   ├── auth.py            # Authentication & authorization
│   │   ├── rules_engine.py    # Commission calculation engine
│   │   └── utils.py           # Utility functions
│   ├── tests/                 # Backend unit tests
│   └── requirements.txt
│
├── frontend/                   # Streamlit frontend
│   ├── app.py                 # Main login page
│   ├── pages/                 # Multi-page app pages
│   │   ├── 1_Agent_Dashboard.py
│   │   ├── 2_Admin_Dashboard.py
│   │   ├── 3_Agent_Management.py
│   │   ├── 4_Policy_Management.py
│   │   ├── 5_Commission_Rules.py
│   │   └── 6_Reports.py
│   ├── components/
│   │   └── auth.py            # Authentication component
│   └── requirements.txt
│
├── ai_agent/                   # AI Code Quality Checker
│   ├── code_quality_checker.py
│   └── requirements.txt
│
├── docs/                       # Documentation
│   ├── Functional_Requirements.md
│   ├── Architecture_Document.md
│   ├── User_Manual.md
│   └── Database_Schema.sql
│
├── tests/                      # Test artifacts
│   ├── test_cases.csv
│   └── traceability_matrix.csv
│
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- (Optional) PostgreSQL database

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd commission_tracking_system
```

2. **Install Backend Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

3. **Install Frontend Dependencies**
```bash
cd ../frontend
pip install -r requirements.txt
```

4. **Install AI Agent Dependencies**
```bash
cd ../ai_agent
pip install -r requirements.txt
```

### Running the Application

#### 1. Start the Backend API

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`
API documentation (Swagger): `http://localhost:8000/docs`

#### 2. Start the Frontend

```bash
cd frontend
streamlit run app.py --server.port 8501
```

The frontend will be available at: `http://localhost:8501`

#### 3. Start the AI Code Quality Checker (Optional)

```bash
cd ai_agent
streamlit run code_quality_checker.py --server.port 8502
```

The AI agent will be available at: `http://localhost:8502`

**Note:** You'll need an Anthropic API key to use the AI agent. Get one at: https://console.anthropic.com/

## 👤 Default Credentials

### Administrator Account
- **Username:** `admin`
- **Password:** `admin123`

### Creating Agent Accounts
Agents must be created by administrators through the Agent Management interface.

## ✨ Key Features

### 1. Authentication & Authorization
- Secure JWT-based authentication
- Role-based access control (Admin/Agent)
- Session management

### 2. Agent Management (Admin Only)
- Create and manage agent profiles
- Set region-specific and time-based targets
- Update agent details and targets

### 3. Policy Management
- Record policy sales with customer details
- Auto-link policies to agents
- Support for multiple policy types (Life Health Vehicle Property)
- Automated policy number generation

### 4. Commission Rules Engine
- Configurable commission rules by:
  - Policy type
  - Premium amount range
  - Tenure range
- Percentage-based rates + flat bonuses
- Tenure multipliers:
  - 5+ years: 1.2x
  - 3-5 years: 1.1x
  - 1-3 years: 1.0x
  - < 1 year: 0.95x
- Automatic commission calculation on policy creation
- Rule versioning with effective dates

### 5. Performance Dashboards

**Agent Dashboard:**
- Total policies sold
- Total premium collected
- Commission earned (paid/pending)
- Monthly target achievement %
- Recent policies and commissions
- Performance trends

**Admin Dashboard:**
- System-wide metrics
- Top performing agents
- Policy distribution by type
- Commission summary (paid/pending)
- Regional performance

### 6. Reports & Exports
- Export commissions (Excel/CSV)
- Export policies (Excel/CSV)
- Export agents (Excel/CSV - Admin only)
- Filter by agent, date range
- Audit-ready reports

### 7. Audit Logging
- All critical operations logged
- User actions tracked
- Timestamp and IP address recording
- Compliance and security

### 8. AI Code Quality Checker
- Analyze code against custom checklists
- Powered by Anthropic Claude Sonnet 4
- Detailed observations and suggestions
- Quality scoring
- Downloadable reports

## 📊 Commission Calculation Logic

### Formula
```
Base Commission = (Premium Amount × Commission Rate%) + Flat Bonus
Tenure Multiplier = Based on policy tenure (see above)
Final Commission = Base Commission × Tenure Multiplier
```

### Rule Matching Process
1. Find all active rules for the policy type
2. Filter by premium range and tenure range
3. Select rule with highest commission rate
4. If no match default to 5% commission

### Example
```
Policy Details:
- Type: Life Insurance
- Premium: ₹150000
- Tenure: 48 months (4 years)

Matching Rule:
- Life Insurance - Premium
- Premium range: ₹100000+
- Tenure range: 12+ months
- Commission Rate: 12%
- Flat Bonus: ₹1000

Calculation:
Base = (150000 × 12%) + 1000 = ₹19000
Tenure Multiplier = 1.1x (3-5 years)
Final Commission = 19000 × 1.1 = ₹20900
```

## 🗄️ Database Schema

### Key Tables

**users** - User accounts with credentials
**agents** - Agent profiles with targets
**policies** - Policy records linked to agents
**commission_rules** - Configurable commission rules
**commissions** - Calculated commissions with payment tracking
**audit_logs** - System audit trail

See `docs/Database_Schema.sql` for complete schema and ER diagram.

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- Role-based access control
- SQL injection prevention (parameterized queries)
- XSS protection
- Input validation
- Audit logging

## 📖 API Documentation

Once the backend is running access the interactive API documentation at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Key API Endpoints

**Authentication:**
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

**Agents:**
- `GET /api/agents/` - List all agents
- `POST /api/agents/` - Create agent (Admin)
- `PUT /api/agents/{id}` - Update agent (Admin)

**Policies:**
- `GET /api/policies/` - List all policies
- `POST /api/policies/` - Create policy
- `GET /api/policies/agent/{id}` - Get agent's policies

**Commission Rules:**
- `GET /api/commission-rules/` - List rules
- `POST /api/commission-rules/` - Create rule (Admin)
- `PUT /api/commission-rules/{id}` - Update rule (Admin)

**Dashboards:**
- `GET /api/dashboard/agent/{id}` - Agent metrics
- `GET /api/dashboard/admin` - Admin metrics

**Reports:**
- `GET /api/export/commissions` - Export commissions
- `GET /api/export/policies` - Export policies
- `GET /api/export/agents` - Export agents (Admin)

## 🧪 Testing

### Test Cases
- 50 comprehensive test cases covering all modules
- Functional non-functional and security testing
- See `tests/test_cases.csv` for complete test suite

### Traceability Matrix
- Maps requirements to test cases
- Ensures complete coverage
- See `tests/traceability_matrix.csv`

### Running Tests
```bash
cd backend
pytest tests/
```

## 📚 Documentation

Detailed documentation available in the `docs/` folder:

1. **Functional_Requirements.md** - Complete requirements specification
2. **Architecture_Document.md** - System architecture and design
3. **User_Manual.md** - End-user guide with screenshots
4. **Database_Schema.sql** - Database schema and ER diagram

## 🤝 Contributing

This is an academic/demonstration project. For improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is created for educational purposes.

## 🆘 Support

For issues or questions:
1. Check the User Manual in `docs/User_Manual.md`
2. Review API documentation at `/docs` endpoint
3. Check test cases for expected behavior

## 🎓 Academic Context

This project demonstrates:
- Full-stack application development
- Rule-based systems implementation
- AI integration (Claude API)
- Software engineering best practices
- Comprehensive documentation
- Testing methodology
- Production-ready code quality

## 📊 System Metrics

- **Backend APIs:** 25+ RESTful endpoints
- **Frontend Pages:** 6 interactive pages
- **Database Tables:** 7 normalized tables
- **Test Cases:** 50 comprehensive tests
- **Commission Rules:** Configurable unlimited
- **Concurrent Users:** Designed for 100+ users
- **Data Export:** Excel and CSV formats
- **AI Integration:** Claude Sonnet 4 API

---

**Built with ❤️ for Insurance Agent Performance Management**
