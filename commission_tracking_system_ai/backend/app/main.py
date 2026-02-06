from fastapi import FastAPI, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import uvicorn

from .database import get_db, init_db
from . import models, schemas, crud, auth
from .rules_engine import CommissionRulesEngine
from .utils import export_to_excel, export_to_csv, generate_policy_number

# Initialize FastAPI app
app = FastAPI(
    title="Agent Commission Tracking System",
    description="A comprehensive system for tracking agent performance and commissions",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database and create default admin user"""
    init_db()
    
    # Create default admin user if not exists
    db = next(get_db())
    admin_user = crud.get_user_by_username(db, "admin")
    if not admin_user:
        admin = schemas.UserCreate(
            username="admin",
            email="admin@commission.com",
            password="admin123",
            role=schemas.UserRole.ADMIN
        )
        crud.create_user(db, admin)
        print("Default admin user created: username=admin, password=admin123")
    
    # Create some default commission rules
    existing_rules = crud.get_all_commission_rules(db)
    if not existing_rules:
        default_rules = [
            schemas.CommissionRuleCreate(
                rule_name="Life Insurance - Standard",
                policy_type=schemas.PolicyType.LIFE,
                min_premium=0,
                max_premium=100000,
                min_tenure=12,
                max_tenure=None,
                commission_rate=10.0,
                flat_bonus=500
            ),
            schemas.CommissionRuleCreate(
                rule_name="Life Insurance - Premium",
                policy_type=schemas.PolicyType.LIFE,
                min_premium=100000,
                max_premium=None,
                min_tenure=12,
                max_tenure=None,
                commission_rate=12.0,
                flat_bonus=1000
            ),
            schemas.CommissionRuleCreate(
                rule_name="Health Insurance - Standard",
                policy_type=schemas.PolicyType.HEALTH,
                min_premium=0,
                max_premium=50000,
                min_tenure=12,
                max_tenure=None,
                commission_rate=8.0,
                flat_bonus=300
            ),
            schemas.CommissionRuleCreate(
                rule_name="Vehicle Insurance - Standard",
                policy_type=schemas.PolicyType.VEHICLE,
                min_premium=0,
                max_premium=None,
                min_tenure=12,
                max_tenure=None,
                commission_rate=7.0,
                flat_bonus=200
            ),
            schemas.CommissionRuleCreate(
                rule_name="Property Insurance - Standard",
                policy_type=schemas.PolicyType.PROPERTY,
                min_premium=0,
                max_premium=None,
                min_tenure=12,
                max_tenure=None,
                commission_rate=9.0,
                flat_bonus=400
            ),
        ]
        for rule in default_rules:
            crud.create_commission_rule(db, rule)
        print("Default commission rules created")
    
    db.close()


# Health check
@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Agent Commission Tracking System API",
        "version": "1.0.0"
    }


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/api/auth/login", response_model=schemas.Token, tags=["Authentication"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Login endpoint - returns JWT token"""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    
    crud.log_audit(db, user.id, "LOGIN", "User", user.id, f"User {user.username} logged in")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_role": user.role,
        "user_id": user.id
    }


@app.get("/api/auth/me", response_model=schemas.UserResponse, tags=["Authentication"])
async def get_current_user_info(
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get current user information"""
    return current_user


# ==================== AGENT ENDPOINTS ====================

@app.post("/api/agents/", response_model=schemas.AgentResponse, tags=["Agents"])
async def create_agent(
    agent: schemas.AgentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Create a new agent (Admin only)"""
    # Check if username or email already exists
    if crud.get_user_by_username(db, agent.username):
        raise HTTPException(status_code=400, detail="Username already registered")
    if crud.get_user_by_email(db, agent.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    return crud.create_agent(db, agent)


@app.get("/api/agents/", response_model=List[schemas.AgentResponse], tags=["Agents"])
async def get_agents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get all agents"""
    return crud.get_all_agents(db, skip=skip, limit=limit)


@app.get("/api/agents/{agent_id}", response_model=schemas.AgentResponse, tags=["Agents"])
async def get_agent(
    agent_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get agent by ID"""
    agent = crud.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@app.put("/api/agents/{agent_id}", response_model=schemas.AgentResponse, tags=["Agents"])
async def update_agent(
    agent_id: int,
    agent_update: schemas.AgentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Update agent (Admin only)"""
    try:
        return crud.update_agent(db, agent_id, agent_update)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== POLICY ENDPOINTS ====================

@app.post("/api/policies/", response_model=schemas.PolicyResponse, tags=["Policies"])
async def create_policy(
    policy: schemas.PolicyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Create a new policy"""
    # Verify agent exists
    agent = crud.get_agent(db, policy.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Auto-generate policy number if not provided
    if not policy.policy_number:
        policy.policy_number = generate_policy_number()
    
    return crud.create_policy(db, policy)


@app.get("/api/policies/", response_model=List[schemas.PolicyResponse], tags=["Policies"])
async def get_policies(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get all policies"""
    return crud.get_all_policies(db, skip=skip, limit=limit)


@app.get("/api/policies/agent/{agent_id}", response_model=List[schemas.PolicyResponse], tags=["Policies"])
async def get_agent_policies(
    agent_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get all policies for a specific agent"""
    return crud.get_policies_by_agent(db, agent_id)


@app.get("/api/policies/{policy_id}", response_model=schemas.PolicyResponse, tags=["Policies"])
async def get_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get policy by ID"""
    policy = crud.get_policy(db, policy_id)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


# ==================== COMMISSION RULE ENDPOINTS ====================

@app.post("/api/commission-rules/", response_model=schemas.CommissionRuleResponse, tags=["Commission Rules"])
async def create_commission_rule(
    rule: schemas.CommissionRuleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Create a new commission rule (Admin only)"""
    return crud.create_commission_rule(db, rule)


@app.get("/api/commission-rules/", response_model=List[schemas.CommissionRuleResponse], tags=["Commission Rules"])
async def get_commission_rules(
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get all commission rules"""
    return crud.get_all_commission_rules(db, active_only=active_only)


@app.get("/api/commission-rules/{rule_id}", response_model=schemas.CommissionRuleResponse, tags=["Commission Rules"])
async def get_commission_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get commission rule by ID"""
    rule = crud.get_commission_rule(db, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Commission rule not found")
    return rule


@app.put("/api/commission-rules/{rule_id}", response_model=schemas.CommissionRuleResponse, tags=["Commission Rules"])
async def update_commission_rule(
    rule_id: int,
    rule_update: schemas.CommissionRuleUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Update commission rule (Admin only)"""
    try:
        return crud.update_commission_rule(db, rule_id, rule_update)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== COMMISSION ENDPOINTS ====================

@app.get("/api/commissions/agent/{agent_id}", response_model=List[schemas.CommissionResponse], tags=["Commissions"])
async def get_agent_commissions(
    agent_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get all commissions for a specific agent"""
    return crud.get_commissions_by_agent(db, agent_id)


@app.get("/api/commissions/unpaid", response_model=List[schemas.CommissionResponse], tags=["Commissions"])
async def get_unpaid_commissions(
    agent_id: int = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get unpaid commissions"""
    return crud.get_unpaid_commissions(db, agent_id=agent_id)


@app.post("/api/commissions/pay", tags=["Commissions"])
async def pay_commissions(
    payment: schemas.CommissionPayment,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Mark commissions as paid (Admin only)"""
    commissions = crud.mark_commissions_paid(db, payment.commission_ids, payment.payment_reference)
    
    crud.log_audit(
        db, current_user.id, "PAY_COMMISSIONS", "Commission", 
        len(payment.commission_ids), 
        f"Paid {len(payment.commission_ids)} commissions with reference: {payment.payment_reference}"
    )
    
    return {"message": f"Successfully paid {len(commissions)} commissions"}


@app.post("/api/commissions/recalculate/{commission_id}", response_model=schemas.CommissionResponse, tags=["Commissions"])
async def recalculate_commission(
    commission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Recalculate a commission (Admin only)"""
    engine = CommissionRulesEngine(db)
    try:
        return engine.recalculate_commission(commission_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== DASHBOARD ENDPOINTS ====================

@app.get("/api/dashboard/agent/{agent_id}", tags=["Dashboard"])
async def get_agent_dashboard(
    agent_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Get agent dashboard metrics"""
    try:
        return crud.get_agent_dashboard_metrics(db, agent_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/dashboard/admin", tags=["Dashboard"])
async def get_admin_dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Get admin dashboard metrics (Admin only)"""
    return crud.get_admin_dashboard_metrics(db)


# ==================== EXPORT ENDPOINTS ====================

@app.get("/api/export/commissions", tags=["Export"])
async def export_commissions(
    agent_id: int = None,
    format: str = "excel",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Export commissions to Excel or CSV"""
    if agent_id:
        commissions = crud.get_commissions_by_agent(db, agent_id)
    else:
        commissions = db.query(models.Commission).all()
    
    # Prepare data
    data = []
    for comm in commissions:
        data.append({
            "Commission ID": comm.id,
            "Agent ID": comm.agent_id,
            "Policy ID": comm.policy_id,
            "Amount": comm.commission_amount,
            "Rate Applied": comm.commission_rate_applied,
            "Flat Bonus": comm.flat_bonus_applied,
            "Tenure Multiplier": comm.tenure_multiplier,
            "Calculation Date": comm.calculation_date.strftime("%Y-%m-%d %H:%M:%S"),
            "Is Paid": "Yes" if comm.is_paid else "No",
            "Payment Date": comm.payment_date.strftime("%Y-%m-%d %H:%M:%S") if comm.payment_date else "",
            "Payment Reference": comm.payment_reference or ""
        })
    
    if format == "excel":
        content = export_to_excel(data, "commissions_export.xlsx")
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=commissions_export.xlsx"}
        )
    else:
        content = export_to_csv(data)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=commissions_export.csv"}
        )


@app.get("/api/export/policies", tags=["Export"])
async def export_policies(
    agent_id: int = None,
    format: str = "excel",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """Export policies to Excel or CSV"""
    if agent_id:
        policies = crud.get_policies_by_agent(db, agent_id)
    else:
        policies = crud.get_all_policies(db, limit=10000)
    
    # Prepare data
    data = []
    for policy in policies:
        data.append({
            "Policy Number": policy.policy_number,
            "Agent ID": policy.agent_name,
            "Policy Type": policy.policy_type,
            "Customer Name": policy.customer_name,
            "Customer Email": policy.customer_email or "",
            "Customer Phone": policy.customer_phone or "",
            "Premium Amount": policy.premium_amount,
            "Tenure (Months)": policy.tenure_months,
            "Issue Date": policy.issue_date.strftime("%Y-%m-%d"),
            "Maturity Date": policy.maturity_date.strftime("%Y-%m-%d") if policy.maturity_date else ""
        })
    
    if format == "excel":
        content = export_to_excel(data, "policies_export.xlsx")
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=policies_export.xlsx"}
        )
    else:
        content = export_to_csv(data)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=policies_export.csv"}
        )


@app.get("/api/export/agents", tags=["Export"])
async def export_agents(
    format: str = "excel",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Export agents to Excel or CSV (Admin only)"""
    agents = crud.get_all_agents(db, limit=10000)
    
    # Prepare data
    data = []
    for agent in agents:
        data.append({
            "Agent ID": agent.id,
            "Name": agent.name,
            "Region": agent.region,
            "Phone": agent.phone or "",
            "Email": agent.user.email,
            "Monthly Target": agent.monthly_target,
            "Quarterly Target": agent.quarterly_target,
            "Annual Target": agent.annual_target,
            "Hire Date": agent.hire_date.strftime("%Y-%m-%d")
        })
    
    if format == "excel":
        content = export_to_excel(data, "agents_export.xlsx")
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=agents_export.xlsx"}
        )
    else:
        content = export_to_csv(data)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=agents_export.csv"}
        )


# ==================== AUDIT LOG ENDPOINTS ====================

# @app.get("/api/audit-logs", tags=["Audit"])
# async def get_audit_logs(
#     limit: int = 100,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(auth.require_admin)
# ):
#     """Get audit logs (Admin only)"""
#     return crud.get_audit_logs(db, limit=limit)




@app.get("/api/audit-logs", tags=["Audit"])
async def get_audit_logs(
   format: str = "excel",
    limit: int = 1000,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    """Export audit logs to Excel or CSV (Admin only)"""
    logs = crud.get_audit_logs(db, limit=limit)

    # Prepare data for export
    data = []
    for log in logs:
        data.append({
            "Log ID": log.id,
            "User ID": log.user_id,
            "Action": log.action,
            "Entity Type": log.entity_type or "",
            "Entity ID": log.entity_id or "",
            "Details": log.details or "",
            "IP Address": log.ip_address or "",
            "Timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else ""
        })


    if format == "excel":
        content = export_to_excel(data, "audit_logs.xlsx")
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=audit_logs.xlsx"}
        )
    else:
        content = export_to_csv(data)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=audit_logs.csv"}
        )
    
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

