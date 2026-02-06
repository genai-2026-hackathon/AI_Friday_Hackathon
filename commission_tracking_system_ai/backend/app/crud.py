from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import List, Optional
from . import models, schemas, auth
from .rules_engine import CommissionRulesEngine


# User CRUD
def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user"""
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        role=user.role.value
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    """Get user by username"""
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get user by email"""
    return db.query(models.User).filter(models.User.email == email).first()


# Agent CRUD
def create_agent(db: Session, agent: schemas.AgentCreate) -> models.Agent:
    """Create a new agent with user account"""
    # Create user account
    user = create_user(db, schemas.UserCreate(
        username=agent.username,
        email=agent.email,
        password=agent.password,
        role=schemas.UserRole.AGENT
    ))
    
    # Create agent profile
    db_agent = models.Agent(
        user_id=user.id,
        name=agent.name,
        region=agent.region,
        phone=agent.phone,
        address=agent.address,
        monthly_target=agent.monthly_target,
        quarterly_target=agent.quarterly_target,
        annual_target=agent.annual_target
    )
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    
    # Log action
    log_audit(db, user.id, "CREATE_AGENT", "Agent", db_agent.id, f"Created agent: {agent.name}")
    
    return db_agent


def get_agent(db: Session, agent_id: int) -> Optional[models.Agent]:
    """Get agent by ID"""
    return db.query(models.Agent).filter(models.Agent.id == agent_id).first()


def get_agent_by_user_id(db: Session, user_id: int) -> Optional[models.Agent]:
    """Get agent by user ID"""
    return db.query(models.Agent).filter(models.Agent.user_id == user_id).first()


def get_all_agents(db: Session, skip: int = 0, limit: int = 100) -> List[models.Agent]:
    """Get all agents"""
    return db.query(models.Agent).offset(skip).limit(limit).all()


def update_agent(db: Session, agent_id: int, agent_update: schemas.AgentUpdate) -> models.Agent:
    """Update agent profile"""
    db_agent = get_agent(db, agent_id)
    if not db_agent:
        raise ValueError(f"Agent {agent_id} not found")
    
    update_data = agent_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_agent, field, value)
    
    db_agent.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_agent)
    
    return db_agent


# Policy CRUD
def create_policy(db: Session, policy: schemas.PolicyCreate) -> models.Policy:
    """Create a new policy and auto-calculate commission"""
    # Calculate maturity date
    maturity_date = datetime.utcnow() + timedelta(days=policy.tenure_months * 30)
    
    db_policy = models.Policy(
        policy_number=policy.policy_number,
        agent_id=policy.agent_id,
        policy_type=policy.policy_type.value,
        customer_name=policy.customer_name,
        customer_email=policy.customer_email,
        customer_phone=policy.customer_phone,
        premium_amount=policy.premium_amount,
        tenure_months=policy.tenure_months,
        maturity_date=maturity_date
    )
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    
    # Auto-calculate commission
    engine = CommissionRulesEngine(db)
    engine.process_policy_commission(db_policy.id)
    
    # Log action
    log_audit(db, None, "CREATE_POLICY", "Policy", db_policy.id, 
              f"Created policy: {policy.policy_number}")
    
    return db_policy


def get_policy(db: Session, policy_id: int) -> Optional[models.Policy]:
    """Get policy by ID"""
    return db.query(models.Policy).filter(models.Policy.id == policy_id).first()


def get_policies_by_agent(db: Session, agent_id: int) -> List[models.Policy]:
    """Get all policies for an agent"""
    return db.query(models.Policy).filter(models.Policy.agent_id == agent_id).all()


def get_all_policies(db: Session, skip: int = 0, limit: int = 100) -> List[models.Policy]:
    """Get all policies"""
    return db.query(models.Policy).offset(skip).limit(limit).all()


# Commission Rule CRUD
def create_commission_rule(db: Session, rule: schemas.CommissionRuleCreate) -> models.CommissionRule:
    """Create a new commission rule"""
    db_rule = models.CommissionRule(
        rule_name=rule.rule_name,
        policy_type=rule.policy_type.value,
        min_premium=rule.min_premium,
        max_premium=rule.max_premium,
        min_tenure=rule.min_tenure,
        max_tenure=rule.max_tenure,
        commission_rate=rule.commission_rate,
        flat_bonus=rule.flat_bonus,
        is_active=rule.is_active
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    
    return db_rule


def get_commission_rule(db: Session, rule_id: int) -> Optional[models.CommissionRule]:
    """Get commission rule by ID"""
    return db.query(models.CommissionRule).filter(models.CommissionRule.id == rule_id).first()


def get_all_commission_rules(db: Session, active_only: bool = False) -> List[models.CommissionRule]:
    """Get all commission rules"""
    query = db.query(models.CommissionRule)
    if active_only:
        query = query.filter(models.CommissionRule.is_active == True)
    return query.all()


def update_commission_rule(
    db: Session, 
    rule_id: int, 
    rule_update: schemas.CommissionRuleUpdate
) -> models.CommissionRule:
    """Update commission rule"""
    db_rule = get_commission_rule(db, rule_id)
    if not db_rule:
        raise ValueError(f"Commission rule {rule_id} not found")
    
    update_data = rule_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_rule, field, value)
    
    db_rule.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_rule)
    
    return db_rule


# Commission CRUD
def get_commissions_by_agent(db: Session, agent_id: int) -> List[models.Commission]:
    """Get all commissions for an agent"""
    return db.query(models.Commission).filter(models.Commission.agent_id == agent_id).all()


def get_unpaid_commissions(db: Session, agent_id: Optional[int] = None) -> List[models.Commission]:
    """Get unpaid commissions"""
    query = db.query(models.Commission).filter(models.Commission.is_paid == False)
    if agent_id:
        query = query.filter(models.Commission.agent_id == agent_id)
    return query.all()


def mark_commissions_paid(
    db: Session, 
    commission_ids: List[int], 
    payment_reference: str
) -> List[models.Commission]:
    """Mark commissions as paid"""
    commissions = db.query(models.Commission).filter(
        models.Commission.id.in_(commission_ids)
    ).all()
    
    for commission in commissions:
        commission.is_paid = True
        commission.payment_date = datetime.utcnow()
        commission.payment_reference = payment_reference
    
    db.commit()
    return commissions


# Dashboard & Analytics
def get_agent_dashboard_metrics(db: Session, agent_id: int) -> dict:
    """Get dashboard metrics for an agent"""
    agent = get_agent(db, agent_id)
    if not agent:
        raise ValueError(f"Agent {agent_id} not found")
    
    # Get all policies
    policies = get_policies_by_agent(db, agent_id)
    
    # Get all commissions
    commissions = get_commissions_by_agent(db, agent_id)
    
    # Calculate metrics
    total_policies = len(policies)
    total_premium_sold = sum(p.premium_amount for p in policies)
    total_commission_earned = sum(c.commission_amount for c in commissions)
    paid_commission = sum(c.commission_amount for c in commissions if c.is_paid)
    pending_commission = total_commission_earned - paid_commission
    
    # Monthly sales (current month)
    current_month = datetime.utcnow().month
    current_year = datetime.utcnow().year
    monthly_sales = sum(
        p.premium_amount for p in policies 
        if p.issue_date.month == current_month and p.issue_date.year == current_year
    )
    
    # Target achievement
    target_achievement_percentage = 0
    if agent.monthly_target > 0:
        target_achievement_percentage = (monthly_sales / agent.monthly_target) * 100
    
    # Recent policies (last 5)
    recent_policies = sorted(policies, key=lambda p: p.issue_date, reverse=True)[:5]
    
    # Recent commissions (last 5)
    recent_commissions = sorted(commissions, key=lambda c: c.calculation_date, reverse=True)[:5]
    
    return {
        "total_policies": total_policies,
        "total_premium_sold": round(total_premium_sold, 2),
        "total_commission_earned": round(total_commission_earned, 2),
        "paid_commission": round(paid_commission, 2),
        "pending_commission": round(pending_commission, 2),
        "monthly_sales": round(monthly_sales, 2),
        "monthly_target": agent.monthly_target,
        "target_achievement_percentage": round(target_achievement_percentage, 2),
        "recent_policies": recent_policies,
        "recent_commissions": recent_commissions
    }


def get_admin_dashboard_metrics(db: Session) -> dict:
    """Get dashboard metrics for admin"""
    # Get all agents
    agents = get_all_agents(db)
    active_agents = [a for a in agents if a.user.is_active]
    
    # Get all policies
    policies = get_all_policies(db, limit=10000)
    
    # Get all commissions
    commissions = db.query(models.Commission).all()
    
    # Calculate metrics
    total_agents = len(agents)
    total_active_agents = len(active_agents)
    total_policies = len(policies)
    total_premium_collected = sum(p.premium_amount for p in policies)
    total_commission_paid = sum(c.commission_amount for c in commissions if c.is_paid)
    total_commission_pending = sum(c.commission_amount for c in commissions if not c.is_paid)
    
    # Top performing agents
    agent_performance = []
    for agent in agents:
        agent_commissions = [c for c in commissions if c.agent_id == agent.id]
        total_earned = sum(c.commission_amount for c in agent_commissions)
        agent_performance.append({
            "agent_id": agent.id,
            "agent_name": agent.name,
            "region": agent.region,
            "total_commission": round(total_earned, 2),
            "total_policies": len([p for p in policies if p.agent_id == agent.id])
        })
    
    top_performing_agents = sorted(agent_performance, key=lambda x: x["total_commission"], reverse=True)[:10]
    
    # Policy distribution by type
    policy_distribution = {}
    for policy in policies:
        policy_distribution[policy.policy_type] = policy_distribution.get(policy.policy_type, 0) + 1
    
    return {
        "total_agents": total_agents,
        "active_agents": total_active_agents,
        "total_policies": total_policies,
        "total_premium_collected": round(total_premium_collected, 2),
        "total_commission_paid": round(total_commission_paid, 2),
        "total_commission_pending": round(total_commission_pending, 2),
        "top_performing_agents": top_performing_agents,
        "policy_distribution": policy_distribution
    }


# Audit Log
def log_audit(
    db: Session, 
    user_id: Optional[int], 
    action: str, 
    entity_type: str, 
    entity_id: int, 
    details: str,
    ip_address: Optional[str] = None
):
    """Log an audit entry"""
    audit_log = models.AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
        ip_address=ip_address
    )
    db.add(audit_log)
    db.commit()


def get_audit_logs(db: Session, limit: int = 100) -> List[models.AuditLog]:
    """Get audit logs"""
    return db.query(models.AuditLog).order_by(models.AuditLog.timestamp.desc()).limit(limit).all()
