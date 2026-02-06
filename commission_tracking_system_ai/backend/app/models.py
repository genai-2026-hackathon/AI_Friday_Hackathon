from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    AGENT = "agent"


class PolicyType(str, enum.Enum):
    LIFE = "life"
    HEALTH = "health"
    VEHICLE = "vehicle"
    PROPERTY = "property"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # Using String for SQLite compatibility
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent_profile = relationship("Agent", back_populates="user", uselist=False, cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")


class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    name = Column(String(100), nullable=False)
    region = Column(String(50), nullable=False)
    phone = Column(String(20))
    address = Column(Text)
    
    # Targets
    monthly_target = Column(Float, default=0.0)
    quarterly_target = Column(Float, default=0.0)
    annual_target = Column(Float, default=0.0)
    
    # Metadata
    hire_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="agent_profile")
    policies = relationship("Policy", back_populates="agent", cascade="all, delete-orphan")
    commissions = relationship("Commission", back_populates="agent")


class Policy(Base):
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String(50), unique=True, nullable=False, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    
    # Policy details
    policy_type = Column(String(20), nullable=False)  # Using String for SQLite compatibility
    customer_name = Column(String(100), nullable=False)
    customer_email = Column(String(100))
    customer_phone = Column(String(20))
    
    # Financial details
    premium_amount = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)
    
    # Dates
    issue_date = Column(DateTime, default=datetime.utcnow)
    maturity_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent", back_populates="policies")
    commission = relationship("Commission", back_populates="policy", uselist=False, cascade="all, delete-orphan")


class CommissionRule(Base):
    __tablename__ = "commission_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String(100), nullable=False)
    policy_type = Column(String(20), nullable=False)  # Using String for SQLite compatibility
    
    # Premium range
    min_premium = Column(Float, default=0.0)
    max_premium = Column(Float, nullable=True)
    
    # Tenure range
    min_tenure = Column(Integer, default=0)
    max_tenure = Column(Integer, nullable=True)
    
    # Commission calculation
    commission_rate = Column(Float, nullable=False)  # Percentage
    flat_bonus = Column(Float, default=0.0)
    
    # Validity period
    effective_from = Column(DateTime, default=datetime.utcnow)
    effective_to = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Commission(Base):
    __tablename__ = "commissions"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id", ondelete="CASCADE"), nullable=False)
    
    # Commission details
    commission_amount = Column(Float, nullable=False)
    commission_rate_applied = Column(Float)
    flat_bonus_applied = Column(Float, default=0.0)
    tenure_multiplier = Column(Float, default=1.0)
    
    # Calculation metadata
    calculation_date = Column(DateTime, default=datetime.utcnow)
    rule_applied = Column(String(100))
    
    # Payment tracking
    is_paid = Column(Boolean, default=False)
    payment_date = Column(DateTime, nullable=True)
    payment_reference = Column(String(100))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent", back_populates="commissions")
    policy = relationship("Policy", back_populates="commission")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    details = Column(Text)
    ip_address = Column(String(50))
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
