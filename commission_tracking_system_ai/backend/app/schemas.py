from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"


class PolicyType(str, Enum):
    LIFE = "life"
    HEALTH = "health"
    VEHICLE = "vehicle"
    PROPERTY = "property"


# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: UserRole


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Agent Schemas
class AgentBase(BaseModel):
    name: str
    region: str
    phone: Optional[str] = None
    address: Optional[str] = None
    monthly_target: float = 0.0
    quarterly_target: float = 0.0
    annual_target: float = 0.0


class AgentCreate(AgentBase):
    username: str
    email: EmailStr
    password: str


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    region: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    monthly_target: Optional[float] = None
    quarterly_target: Optional[float] = None
    annual_target: Optional[float] = None


class AgentResponse(AgentBase):
    id: int
    user_id: int
    hire_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


# Policy Schemas
class PolicyBase(BaseModel):
    policy_number: str
    policy_type: PolicyType
    customer_name: str
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    premium_amount: float
    tenure_months: int
    
    @validator('premium_amount')
    def premium_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Premium amount must be positive')
        return v
    
    @validator('tenure_months')
    def tenure_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Tenure must be positive')
        return v


class PolicyCreate(PolicyBase):
    agent_id: int


class PolicyUpdate(BaseModel):
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None


class PolicyResponse(PolicyBase):
    id: int
    agent_id: int
    issue_date: datetime
    maturity_date: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Commission Rule Schemas
class CommissionRuleBase(BaseModel):
    rule_name: str
    policy_type: PolicyType
    min_premium: float = 0.0
    max_premium: Optional[float] = None
    min_tenure: int = 0
    max_tenure: Optional[int] = None
    commission_rate: float
    flat_bonus: float = 0.0
    is_active: bool = True


class CommissionRuleCreate(CommissionRuleBase):
    pass


class CommissionRuleUpdate(BaseModel):
    rule_name: Optional[str] = None
    min_premium: Optional[float] = None
    max_premium: Optional[float] = None
    min_tenure: Optional[int] = None
    max_tenure: Optional[int] = None
    commission_rate: Optional[float] = None
    flat_bonus: Optional[float] = None
    is_active: Optional[bool] = None


class CommissionRuleResponse(CommissionRuleBase):
    id: int
    effective_from: datetime
    effective_to: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Commission Schemas
class CommissionResponse(BaseModel):
    id: int
    agent_id: int
    policy_id: int
    commission_amount: float
    commission_rate_applied: Optional[float] = None
    flat_bonus_applied: float = 0.0
    tenure_multiplier: float = 1.0
    calculation_date: datetime
    rule_applied: Optional[str] = None
    is_paid: bool = True
    payment_date: Optional[datetime] = None
    payment_reference: Optional[str] = None
    
    class Config:
        from_attributes = True


class CommissionPayment(BaseModel):
    commission_ids: List[int]
    payment_reference: str


# Dashboard Schemas
class AgentDashboardMetrics(BaseModel):
    total_policies: int
    total_premium_sold: float
    total_commission_earned: float
    paid_commission: float
    pending_commission: float
    monthly_sales: float
    monthly_target: float
    target_achievement_percentage: float
    recent_policies: List[PolicyResponse]
    recent_commissions: List[CommissionResponse]


class AdminDashboardMetrics(BaseModel):
    total_agents: int
    active_agents: int
    total_policies: int
    total_premium_collected: float
    total_commission_paid: float
    total_commission_pending: float
    top_performing_agents: List[dict]
    policy_distribution: dict
    monthly_trends: dict


# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str
    user_role: str
    user_id: int


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None
