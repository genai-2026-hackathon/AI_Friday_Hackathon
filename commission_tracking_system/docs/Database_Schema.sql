-- Agent Commission Tracking System - Database Schema
-- Database: SQLite / PostgreSQL Compatible
-- Version: 1.0.0

-- ============================================================
-- TABLE: users
-- Description: User accounts for authentication
-- ============================================================
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'agent')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- ============================================================
-- TABLE: agents
-- Description: Agent profiles with targets and contact info
-- ============================================================
CREATE TABLE agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    monthly_target REAL DEFAULT 0.0,
    quarterly_target REAL DEFAULT 0.0,
    annual_target REAL DEFAULT 0.0,
    hire_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_agents_user_id ON agents(user_id);
CREATE INDEX idx_agents_region ON agents(region);
CREATE INDEX idx_agents_name ON agents(name);

-- ============================================================
-- TABLE: policies
-- Description: Insurance policies sold by agents
-- ============================================================
CREATE TABLE policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_number VARCHAR(50) UNIQUE NOT NULL,
    agent_id INTEGER NOT NULL,
    policy_type VARCHAR(20) NOT NULL CHECK (policy_type IN ('life', 'health', 'vehicle', 'property')),
    customer_name VARCHAR(100) NOT NULL,
    customer_email VARCHAR(100),
    customer_phone VARCHAR(20),
    premium_amount REAL NOT NULL CHECK (premium_amount > 0),
    tenure_months INTEGER NOT NULL CHECK (tenure_months > 0),
    issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    maturity_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id) ON DELETE CASCADE
);

CREATE INDEX idx_policies_policy_number ON policies(policy_number);
CREATE INDEX idx_policies_agent_id ON policies(agent_id);
CREATE INDEX idx_policies_policy_type ON policies(policy_type);
CREATE INDEX idx_policies_issue_date ON policies(issue_date);

-- ============================================================
-- TABLE: commission_rules
-- Description: Configurable rules for commission calculation
-- ============================================================
CREATE TABLE commission_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_name VARCHAR(100) NOT NULL,
    policy_type VARCHAR(20) NOT NULL CHECK (policy_type IN ('life', 'health', 'vehicle', 'property')),
    min_premium REAL DEFAULT 0.0,
    max_premium REAL,
    min_tenure INTEGER DEFAULT 0,
    max_tenure INTEGER,
    commission_rate REAL NOT NULL CHECK (commission_rate >= 0 AND commission_rate <= 100),
    flat_bonus REAL DEFAULT 0.0,
    effective_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    effective_to TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_commission_rules_policy_type ON commission_rules(policy_type);
CREATE INDEX idx_commission_rules_is_active ON commission_rules(is_active);
CREATE INDEX idx_commission_rules_effective_dates ON commission_rules(effective_from, effective_to);

-- ============================================================
-- TABLE: commissions
-- Description: Calculated commissions for policies
-- ============================================================
CREATE TABLE commissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    commission_amount REAL NOT NULL,
    commission_rate_applied REAL,
    flat_bonus_applied REAL DEFAULT 0.0,
    tenure_multiplier REAL DEFAULT 1.0,
    calculation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rule_applied VARCHAR(100),
    is_paid BOOLEAN DEFAULT FALSE,
    payment_date TIMESTAMP,
    payment_reference VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (policy_id) REFERENCES policies(id) ON DELETE CASCADE
);

CREATE INDEX idx_commissions_agent_id ON commissions(agent_id);
CREATE INDEX idx_commissions_policy_id ON commissions(policy_id);
CREATE INDEX idx_commissions_is_paid ON commissions(is_paid);
CREATE INDEX idx_commissions_calculation_date ON commissions(calculation_date);

-- ============================================================
-- TABLE: audit_logs
-- Description: Audit trail for system activities
-- ============================================================
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    details TEXT,
    ip_address VARCHAR(50),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);

-- ============================================================
-- INITIAL DATA
-- ============================================================

-- Default Admin User
-- Username: admin
-- Password: admin123 (hashed)
INSERT INTO users (username, email, password_hash, role, is_active)
VALUES (
    'admin',
    'admin@commission.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5aqCBFNR3jqJ6',
    'admin',
    TRUE
);

-- Default Commission Rules
INSERT INTO commission_rules (rule_name, policy_type, min_premium, max_premium, min_tenure, max_tenure, commission_rate, flat_bonus, is_active)
VALUES
    ('Life Insurance - Standard', 'life', 0, 100000, 12, NULL, 10.0, 500, TRUE),
    ('Life Insurance - Premium', 'life', 100000, NULL, 12, NULL, 12.0, 1000, TRUE),
    ('Health Insurance - Standard', 'health', 0, 50000, 12, NULL, 8.0, 300, TRUE),
    ('Vehicle Insurance - Standard', 'vehicle', 0, NULL, 12, NULL, 7.0, 200, TRUE),
    ('Property Insurance - Standard', 'property', 0, NULL, 12, NULL, 9.0, 400, TRUE);

-- ============================================================
-- ENTITY RELATIONSHIP DIAGRAM (Text Format)
-- ============================================================

/*
┌──────────────────┐
│      users       │
├──────────────────┤
│ PK: id           │
│    username      │
│    email         │
│    password_hash │
│    role          │
│    is_active     │
└────────┬─────────┘
         │ 1
         │
         │ user_id
         │
┌────────┴─────────┐
│     agents       │
├──────────────────┤
│ PK: id           │
│ FK: user_id      │
│    name          │
│    region        │
│    *_target      │
└────────┬─────────┘
         │ 1
         │
         │ agent_id
         │ N
┌────────┴─────────┐         ┌──────────────────┐
│    policies      │────N:1──│ commission_rules │
├──────────────────┤         ├──────────────────┤
│ PK: id           │         │ PK: id           │
│ FK: agent_id     │         │    rule_name     │
│    policy_number │         │    policy_type   │
│    policy_type   │         │    *_premium     │
│    customer_*    │         │    *_tenure      │
│    premium_*     │         │    commission_*  │
│    tenure_months │         └──────────────────┘
└────────┬─────────┘
         │ 1
         │
         │ policy_id
         │ 1
┌────────┴─────────┐
│   commissions    │
├──────────────────┤
│ PK: id           │
│ FK: agent_id     │
│ FK: policy_id    │
│    amount        │
│    is_paid       │
│    payment_*     │
└──────────────────┘

┌──────────────────┐
│   audit_logs     │
├──────────────────┤
│ PK: id           │
│ FK: user_id      │
│    action        │
│    entity_*      │
│    timestamp     │
└──────────────────┘
*/

-- ============================================================
-- SAMPLE QUERIES
-- ============================================================

-- Get all policies for an agent with commission details
SELECT 
    p.policy_number,
    p.customer_name,
    p.premium_amount,
    p.tenure_months,
    c.commission_amount,
    c.is_paid,
    c.payment_date
FROM policies p
LEFT JOIN commissions c ON p.id = c.policy_id
WHERE p.agent_id = ?
ORDER BY p.issue_date DESC;

-- Get agent performance metrics
SELECT 
    a.name,
    a.region,
    COUNT(p.id) as total_policies,
    SUM(p.premium_amount) as total_premium,
    SUM(c.commission_amount) as total_commission,
    SUM(CASE WHEN c.is_paid THEN c.commission_amount ELSE 0 END) as paid_commission,
    SUM(CASE WHEN NOT c.is_paid THEN c.commission_amount ELSE 0 END) as pending_commission
FROM agents a
LEFT JOIN policies p ON a.id = p.agent_id
LEFT JOIN commissions c ON p.id = c.policy_id
WHERE a.id = ?
GROUP BY a.id;

-- Find matching commission rule for a policy
SELECT *
FROM commission_rules
WHERE policy_type = ?
    AND is_active = TRUE
    AND effective_from <= CURRENT_TIMESTAMP
    AND (effective_to IS NULL OR effective_to >= CURRENT_TIMESTAMP)
    AND min_premium <= ?
    AND (max_premium IS NULL OR max_premium >= ?)
    AND min_tenure <= ?
    AND (max_tenure IS NULL OR max_tenure >= ?)
ORDER BY commission_rate DESC
LIMIT 1;

-- Top performing agents
SELECT 
    a.name,
    a.region,
    COUNT(p.id) as policies_count,
    SUM(c.commission_amount) as total_commission
FROM agents a
LEFT JOIN policies p ON a.id = p.agent_id
LEFT JOIN commissions c ON p.id = c.policy_id
GROUP BY a.id
ORDER BY total_commission DESC
LIMIT 10;

-- Policy distribution by type
SELECT 
    policy_type,
    COUNT(*) as count,
    SUM(premium_amount) as total_premium
FROM policies
GROUP BY policy_type;

-- Unpaid commissions summary
SELECT 
    a.name as agent_name,
    COUNT(c.id) as unpaid_count,
    SUM(c.commission_amount) as unpaid_amount
FROM commissions c
JOIN agents a ON c.agent_id = a.id
WHERE c.is_paid = FALSE
GROUP BY a.id
ORDER BY unpaid_amount DESC;

-- ============================================================
-- BACKUP AND MAINTENANCE
-- ============================================================

-- Backup command (SQLite)
-- .backup main backup.db

-- Vacuum database to optimize
-- VACUUM;

-- Check integrity
-- PRAGMA integrity_check;

-- ============================================================
-- MIGRATION NOTES
-- ============================================================

/*
For PostgreSQL migration:
1. Change INTEGER to SERIAL for auto-increment PKs
2. Change BOOLEAN to BOOL
3. Change REAL to NUMERIC(10,2)
4. Change TIMESTAMP to TIMESTAMPTZ
5. Add proper constraints and sequences
*/

-- ============================================================
-- END OF SCHEMA
-- ============================================================
