"""
Enhanced Database Reader
- Safe query execution with validation
- Database statistics and metadata
- Connection pooling
- Error handling
"""

from sqlalchemy import create_engine, text, inspect
from sqlalchemy.pool import StaticPool
import pandas as pd
import os
from typing import Dict


# -------------------------------------------------
# Database Configuration
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Try multiple possible locations for the database
POSSIBLE_DB_PATHS = [
    "Y:\Hackathon\Chennai\Siruseri\TEAM_5\Hackathon\Ashwin\commission_tracking_system\commission_tracking_system\backend\commission_tracking.db",
    os.path.abspath(os.path.join(BASE_DIR, "../../backend/commission_tracking.db")),
    # os.path.abspath(os.path.join(BASE_DIR, "../commission_tracking.db")),
    # os.path.abspath(os.path.join(BASE_DIR, "commission_tracking.db")),
]

DB_PATH = None
for path in POSSIBLE_DB_PATHS:
    if os.path.exists(path):
        DB_PATH = path
        break

if not DB_PATH:
    # Use first path as default (will be created if needed)
    DB_PATH = POSSIBLE_DB_PATHS[0]
    print(f"Warning: Database not found. Will use: {DB_PATH}")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DB_PATH}"
)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False  # Set to True for SQL debugging
)


# -------------------------------------------------
# Allowed Tables (Security)
# -------------------------------------------------
ALLOWED_TABLES = {
    "agents",
    "policies",
    "commissions",
    "commission_rules",
    "users",
    "audit_logs"
}


# -------------------------------------------------
# SQL Validation
# -------------------------------------------------
def validate_sql(sql: str) -> bool:
    """
    Validate SQL query for security
    
    Args:
        sql: SQL query string
        
    Returns:
        bool: True if valid, raises ValueError if invalid
    """
    sql_lower = sql.lower().strip()
    
    # Must start with SELECT
    if not sql_lower.startswith("select"):
        raise ValueError("Only SELECT queries are allowed. This is a read-only interface.")
    
    # Check for dangerous keywords
    dangerous_keywords = [
        "delete", "update", "insert", "drop", "alter", 
        "truncate", "create", "replace", "exec", "execute"
    ]
    
    for keyword in dangerous_keywords:
        if keyword in sql_lower:
            raise ValueError(f"Unsafe SQL operation detected: {keyword.upper()}. Only SELECT queries are permitted.")
    
    # Check for semicolons (prevents query stacking)
    if sql.count(';') > 1:
        raise ValueError("Multiple statements detected. Only single SELECT queries are allowed.")
    
    return True


# -------------------------------------------------
# Safe Query Execution
# -------------------------------------------------
def run_safe_query(sql: str) -> pd.DataFrame:
    """
    Execute a safe SELECT query and return results as DataFrame
    
    Args:
        sql: SELECT query string
        
    Returns:
        pd.DataFrame: Query results
        
    Raises:
        ValueError: If query is invalid or unsafe
        Exception: If database error occurs
    """
    
    # Validate query
    validate_sql(sql)
    
    try:
        with engine.connect() as conn:
            # Execute query
            result = pd.read_sql(text(sql), conn)
            
            # Format numeric columns nicely
            for col in result.columns:
                if result[col].dtype in ['float64', 'float32']:
                    # Round to 2 decimal places for currency
                    if 'amount' in col.lower() or 'commission' in col.lower() or 'premium' in col.lower() or 'target' in col.lower():
                        result[col] = result[col].round(2)
            
            return result
            
    except Exception as e:
        raise Exception(f"Database query failed: {str(e)}")


# -------------------------------------------------
# Database Statistics
# -------------------------------------------------
def get_database_stats() -> Dict[str, any]:
    """
    Get overview statistics from the database
    
    Returns:
        Dict: Database statistics
    """
    
    try:
        stats = {}
        
        with engine.connect() as conn:
            # Total agents
            result = conn.execute(text("SELECT COUNT(*) as count FROM agents"))
            stats["total_agents"] = result.fetchone()[0]
            
            # Total policies
            result = conn.execute(text("SELECT COUNT(*) as count FROM policies"))
            stats["total_policies"] = result.fetchone()[0]
            
            # Total commissions amount
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) as total FROM commissions"))
            stats["total_commissions"] = round(result.fetchone()[0], 2)
            
            # Pending commissions
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) as total FROM commissions WHERE is_paid = 0"))
            stats["pending_commissions"] = round(result.fetchone()[0], 2)
            
            # Paid commissions
            result = conn.execute(text("SELECT COALESCE(SUM(commission_amount), 0) as total FROM commissions WHERE is_paid = 1"))
            stats["paid_commissions"] = round(result.fetchone()[0], 2)
            
            # Active commission rules
            result = conn.execute(text("SELECT COUNT(*) as count FROM commission_rules WHERE is_active = 1"))
            stats["active_rules"] = result.fetchone()[0]
            
            # Policy types breakdown
            result = conn.execute(text("""
                SELECT policy_type, COUNT(*) as count 
                FROM policies 
                GROUP BY policy_type
            """))
            stats["policy_breakdown"] = {row[0]: row[1] for row in result}
            
        return stats
        
    except Exception as e:
        print(f"Error getting database stats: {e}")
        return {
            "total_agents": 0,
            "total_policies": 0,
            "total_commissions": 0,
            "pending_commissions": 0,
            "paid_commissions": 0,
            "active_rules": 0,
            "policy_breakdown": {}
        }


# -------------------------------------------------
# Database Metadata
# -------------------------------------------------
def get_table_info(table_name: str) -> Dict:
    """
    Get metadata about a specific table
    
    Args:
        table_name: Name of the table
        
    Returns:
        Dict: Table metadata including columns and types
    """
    
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Table {table_name} is not accessible")
    
    try:
        inspector = inspect(engine)
        
        columns = inspector.get_columns(table_name)
        
        return {
            "table_name": table_name,
            "columns": [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True)
                }
                for col in columns
            ]
        }
        
    except Exception as e:
        raise Exception(f"Failed to get table info: {str(e)}")


def get_all_tables_info() -> Dict[str, Dict]:
    """
    Get metadata for all accessible tables
    
    Returns:
        Dict: Metadata for all tables
    """
    
    tables_info = {}
    
    for table in ALLOWED_TABLES:
        try:
            tables_info[table] = get_table_info(table)
        except:
            pass
    
    return tables_info


# -------------------------------------------------
# Query Examples
# -------------------------------------------------
def get_example_queries() -> Dict[str, str]:
    """
    Get example queries for testing
    
    Returns:
        Dict: Example queries with descriptions
    """
    
    return {
        "Count Agents": "SELECT COUNT(*) as total_agents FROM agents",
        
        "Top Agents by Commission": """
            SELECT a.name, SUM(c.commission_amount) as total_commission
            FROM agents a
            JOIN commissions c ON a.id = c.agent_id
            GROUP BY a.id, a.name
            ORDER BY total_commission DESC
            LIMIT 10
        """,
        
        "Unpaid Commissions": """
            SELECT SUM(commission_amount) as unpaid_total
            FROM commissions
            WHERE is_paid = 0
        """,
        
        "Policies by Type": """
            SELECT policy_type, COUNT(*) as count, SUM(premium_amount) as total_premium
            FROM policies
            GROUP BY policy_type
        """,
        
        "Agent Performance": """
            SELECT 
                a.name,
                a.region,
                COUNT(p.id) as policies_sold,
                SUM(p.premium_amount) as total_premium,
                SUM(c.commission_amount) as total_commission,
                a.monthly_target,
                CASE 
                    WHEN a.monthly_target > 0 
                    THEN ROUND((SUM(p.premium_amount) / a.monthly_target) * 100, 2)
                    ELSE 0
                END as target_achievement_pct
            FROM agents a
            LEFT JOIN policies p ON a.id = p.agent_id
            LEFT JOIN commissions c ON a.id = c.agent_id
            GROUP BY a.id, a.name, a.region, a.monthly_target
        """
    }


# -------------------------------------------------
# Health Check
# -------------------------------------------------
def check_database_connection() -> bool:
    """
    Check if database connection is working
    
    Returns:
        bool: True if connection is successful
    """
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            return result.fetchone()[0] == 1
    except:
        return False


# -------------------------------------------------
# Initialization
# -------------------------------------------------
def initialize_database():
    """
    Initialize database connection and verify tables exist
    """
    
    if not check_database_connection():
        raise Exception("Failed to connect to database")
    
    # Verify tables exist
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    
    missing_tables = ALLOWED_TABLES - existing_tables
    
    if missing_tables:
        print(f"Warning: Missing tables: {missing_tables}")
        print("Please ensure the database is properly initialized.")


# Initialize on import
try:
    initialize_database()
    print(f"✓ Database connected: {DB_PATH}")
except Exception as e:
    print(f"⚠ Database initialization warning: {e}")
