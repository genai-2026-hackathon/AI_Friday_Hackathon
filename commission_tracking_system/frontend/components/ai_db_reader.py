"""
AI Database Reader Component
Safe database query execution for AI Assistant
"""

from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
import pandas as pd
import os
from typing import Dict

# Database path - look for database in backend folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

POSSIBLE_DB_PATHS = [
    os.path.abspath(os.path.join(BASE_DIR, "../../backend/commission_tracking.db")),
    os.path.abspath(os.path.join(BASE_DIR, "../../../backend/commission_tracking.db")),
    os.path.abspath(os.path.join(BASE_DIR, "../../commission_tracking.db")),
]

DB_PATH = None
for path in POSSIBLE_DB_PATHS:
    if os.path.exists(path):
        DB_PATH = path
        break

if not DB_PATH:
    DB_PATH = POSSIBLE_DB_PATHS[0]

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False
)

ALLOWED_TABLES = {"agents", "policies", "commissions", "commission_rules", "users", "audit_logs"}

def validate_sql(sql: str) -> bool:
    """Validate SQL for security"""
    sql_lower = sql.lower().strip()
    
    if not sql_lower.startswith("select"):
        raise ValueError("Only SELECT queries allowed")
    
    dangerous = ["delete", "update", "insert", "drop", "alter", "truncate", "exec"]
    for keyword in dangerous:
        if keyword in sql_lower:
            raise ValueError(f"Unsafe SQL: {keyword.upper()}")
    
    if sql.count(';') > 1:
        raise ValueError("Multiple statements not allowed")
    
    return True

def run_safe_query(sql: str) -> pd.DataFrame:
    """Execute safe SELECT query"""
    validate_sql(sql)
    
    try:
        with engine.connect() as conn:
            result = pd.read_sql(text(sql), conn)
            
            # Format numeric columns
            for col in result.columns:
                if result[col].dtype in ['float64', 'float32']:
                    if any(word in col.lower() for word in ['amount', 'commission', 'premium', 'target']):
                        result[col] = result[col].round(2)
            
            return result
    except Exception as e:
        raise Exception(f"Database query failed: {str(e)}")

def get_database_stats() -> Dict:
    """Get database statistics"""
    try:
        stats = {}
        
        with engine.connect() as conn:
            # Total agents
            result = conn.execute(text("SELECT COUNT(*) FROM agents"))
            stats["total_agents"] = result.fetchone()[0]
            
            # Total policies
            result = conn.execute(text("SELECT COUNT(*) FROM policies"))
            stats["total_policies"] = result.fetchone()[0]
            
            # Total commissions
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) FROM commissions"))
            stats["total_commissions"] = round(result.fetchone()[0], 2)
            
            # Pending commissions
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) FROM commissions WHERE is_paid = 0"))
            stats["pending_commissions"] = round(result.fetchone()[0], 2)
            
            # Paid commissions
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) FROM commissions WHERE is_paid = 1"))
            stats["paid_commissions"] = round(result.fetchone()[0], 2)
        
        return stats
    except:
        return {
            "total_agents": 0,
            "total_policies": 0,
            "total_commissions": 0,
            "pending_commissions": 0,
            "paid_commissions": 0
        }

def check_database_connection() -> bool:
    """Check database connection"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            return result.fetchone()[0] == 1
    except:
        return False
