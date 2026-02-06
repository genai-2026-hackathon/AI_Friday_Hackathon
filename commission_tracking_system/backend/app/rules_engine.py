from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from . import models


class CommissionRulesEngine:
    """
    Rule-based engine for calculating commissions based on predefined rules
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_commission(self, policy: models.Policy) -> float:
        """
        Calculate commission based on policy details and matching rules
        
        Returns:
            float: Calculated commission amount
        """
        # Find applicable rule
        rule = self._find_matching_rule(policy)
        
        if not rule:
            # Default commission if no rule matches
            return self._calculate_default_commission(policy)
        
        # Calculate base commission
        base_commission = (policy.premium_amount * rule.commission_rate) / 100
        
        # Add flat bonus if applicable
        total_commission = base_commission + rule.flat_bonus
        
        # Apply tenure multiplier
        tenure_multiplier = self._get_tenure_multiplier(policy.tenure_months)
        total_commission *= tenure_multiplier
        
        return round(total_commission, 2)
    
    def _find_matching_rule(self, policy: models.Policy) -> Optional[models.CommissionRule]:
        """
        Find the most specific matching rule for a policy
        """
        current_date = datetime.utcnow()
        
        # Get all active rules for the policy type
        rules = self.db.query(models.CommissionRule).filter(
            models.CommissionRule.policy_type == policy.policy_type,
            models.CommissionRule.is_active == True,
            models.CommissionRule.effective_from <= current_date
        ).filter(
            (models.CommissionRule.effective_to.is_(None)) | 
            (models.CommissionRule.effective_to >= current_date)
        ).all()
        
        # Filter by premium and tenure ranges
        matching_rules = []
        for rule in rules:
            if self._matches_premium_range(policy.premium_amount, rule):
                if self._matches_tenure_range(policy.tenure_months, rule):
                    matching_rules.append(rule)
        
        # Return rule with highest commission rate
        if matching_rules:
            return max(matching_rules, key=lambda r: r.commission_rate)
        
        return None
    
    def _matches_premium_range(self, premium: float, rule: models.CommissionRule) -> bool:
        """Check if premium falls within rule's range"""
        if premium < rule.min_premium:
            return False
        if rule.max_premium and premium > rule.max_premium:
            return False
        return True
    
    def _matches_tenure_range(self, tenure: int, rule: models.CommissionRule) -> bool:
        """Check if tenure falls within rule's range"""
        if tenure < rule.min_tenure:
            return False
        if rule.max_tenure and tenure > rule.max_tenure:
            return False
        return True
    
    def _get_tenure_multiplier(self, tenure_months: int) -> float:
        """
        Apply tenure-based multiplier
        - 5+ years: 1.2x
        - 3-5 years: 1.1x
        - 1-3 years: 1.0x
        - < 1 year: 0.95x
        """
        if tenure_months >= 60:  # 5+ years
            return 1.2
        elif tenure_months >= 36:  # 3-5 years
            return 1.1
        elif tenure_months >= 12:  # 1-3 years
            return 1.0
        else:  # < 1 year
            return 0.95
    
    def _calculate_default_commission(self, policy: models.Policy) -> float:
        """
        Calculate default commission when no rule matches
        Default: 5% of premium with tenure multiplier
        """
        base_commission = policy.premium_amount * 0.05
        tenure_multiplier = self._get_tenure_multiplier(policy.tenure_months)
        return round(base_commission * tenure_multiplier, 2)
    
    def process_policy_commission(
        self, 
        policy_id: int, 
        rule_id: Optional[int] = None
    ) -> models.Commission:
        """
        Process and save commission for a policy
        
        Args:
            policy_id: ID of the policy
            rule_id: Optional specific rule to apply
            
        Returns:
            Commission: Created commission record
        """
        policy = self.db.query(models.Policy).filter(
            models.Policy.id == policy_id
        ).first()
        
        if not policy:
            raise ValueError(f"Policy {policy_id} not found")
        
        # Check if commission already exists
        existing = self.db.query(models.Commission).filter(
            models.Commission.policy_id == policy_id
        ).first()
        
        if existing:
            return existing
        
        # Find or use specified rule
        if rule_id:
            rule = self.db.query(models.CommissionRule).filter(
                models.CommissionRule.id == rule_id
            ).first()
        else:
            rule = self._find_matching_rule(policy)
        
        # Calculate commission
        commission_amount = self.calculate_commission(policy)
        tenure_multiplier = self._get_tenure_multiplier(policy.tenure_months)
        
        # Create commission record
        commission = models.Commission(
            agent_id=policy.agent_id,
            policy_id=policy.id,
            commission_amount=commission_amount,
            commission_rate_applied=rule.commission_rate if rule else 5.0,
            flat_bonus_applied=rule.flat_bonus if rule else 0.0,
            tenure_multiplier=tenure_multiplier,
            calculation_date=datetime.utcnow(),
            rule_applied=rule.rule_name if rule else "Default Rule",
            is_paid=False
        )
        
        self.db.add(commission)
        self.db.commit()
        self.db.refresh(commission)
        
        return commission
    
    def recalculate_commission(self, commission_id: int) -> models.Commission:
        """
        Recalculate an existing commission
        """
        commission = self.db.query(models.Commission).filter(
            models.Commission.id == commission_id
        ).first()
        
        if not commission:
            raise ValueError(f"Commission {commission_id} not found")
        
        if commission.is_paid:
            raise ValueError("Cannot recalculate paid commission")
        
        # Get the policy
        policy = commission.policy
        
        # Recalculate
        new_amount = self.calculate_commission(policy)
        rule = self._find_matching_rule(policy)
        tenure_multiplier = self._get_tenure_multiplier(policy.tenure_months)
        
        # Update commission
        commission.commission_amount = new_amount
        commission.commission_rate_applied = rule.commission_rate if rule else 5.0
        commission.flat_bonus_applied = rule.flat_bonus if rule else 0.0
        commission.tenure_multiplier = tenure_multiplier
        commission.rule_applied = rule.rule_name if rule else "Default Rule"
        commission.calculation_date = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(commission)
        
        return commission
