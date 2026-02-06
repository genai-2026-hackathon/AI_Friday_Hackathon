"""
Unit tests for Commission Rules Engine
Run with: pytest tests/test_rules_engine.py -v
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from database import Base
from models import Policy, CommissionRule
from rules_engine import CommissionRulesEngine


# Test database setup
@pytest.fixture(scope="function")
def db_session():
    """Create a test database session"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    yield session
    
    session.close()


@pytest.fixture
def sample_rules(db_session):
    """Create sample commission rules"""
    rules = [
        CommissionRule(
            rule_name="Life Insurance - Standard",
            policy_type="life",
            min_premium=0,
            max_premium=100000,
            min_tenure=12,
            max_tenure=None,
            commission_rate=10.0,
            flat_bonus=500,
            is_active=True
        ),
        CommissionRule(
            rule_name="Life Insurance - Premium",
            policy_type="life",
            min_premium=100000,
            max_premium=None,
            min_tenure=12,
            max_tenure=None,
            commission_rate=12.0,
            flat_bonus=1000,
            is_active=True
        ),
        CommissionRule(
            rule_name="Health Insurance - Standard",
            policy_type="health",
            min_premium=0,
            max_premium=None,
            min_tenure=12,
            max_tenure=None,
            commission_rate=8.0,
            flat_bonus=300,
            is_active=True
        ),
    ]
    
    for rule in rules:
        db_session.add(rule)
    db_session.commit()
    
    return rules


class TestCommissionRulesEngine:
    """Test cases for Commission Rules Engine"""
    
    def test_calculate_commission_life_standard(self, db_session, sample_rules):
        """Test commission calculation for standard life insurance"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-001",
            agent_id=1,
            policy_type="life",
            customer_name="John Doe",
            premium_amount=50000,
            tenure_months=24
        )
        
        commission = engine.calculate_commission(policy)
        
        # Expected: (50000 * 0.10) + 500 = 5500 * 1.0 (tenure multiplier) = 5500
        assert commission == 5500.0
    
    def test_calculate_commission_life_premium(self, db_session, sample_rules):
        """Test commission calculation for premium life insurance"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-002",
            agent_id=1,
            policy_type="life",
            customer_name="Jane Smith",
            premium_amount=150000,
            tenure_months=48
        )
        
        commission = engine.calculate_commission(policy)
        
        # Expected: (150000 * 0.12) + 1000 = 19000 * 1.1 (3-5 years) = 20900
        assert commission == 20900.0
    
    def test_calculate_commission_health(self, db_session, sample_rules):
        """Test commission calculation for health insurance"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-003",
            agent_id=1,
            policy_type="health",
            customer_name="Bob Johnson",
            premium_amount=30000,
            tenure_months=12
        )
        
        commission = engine.calculate_commission(policy)
        
        # Expected: (30000 * 0.08) + 300 = 2700 * 1.0 (1-3 years) = 2700
        assert commission == 2700.0
    
    def test_tenure_multiplier_5_plus_years(self, db_session, sample_rules):
        """Test tenure multiplier for 5+ years"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-004",
            agent_id=1,
            policy_type="life",
            customer_name="Alice Brown",
            premium_amount=50000,
            tenure_months=72  # 6 years
        )
        
        commission = engine.calculate_commission(policy)
        
        # Expected: (50000 * 0.10) + 500 = 5500 * 1.2 (5+ years) = 6600
        assert commission == 6600.0
    
    def test_tenure_multiplier_3_to_5_years(self, db_session, sample_rules):
        """Test tenure multiplier for 3-5 years"""
        engine = CommissionRulesEngine(db_session)
        
        multiplier = engine._get_tenure_multiplier(48)  # 4 years
        assert multiplier == 1.1
    
    def test_tenure_multiplier_1_to_3_years(self, db_session, sample_rules):
        """Test tenure multiplier for 1-3 years"""
        engine = CommissionRulesEngine(db_session)
        
        multiplier = engine._get_tenure_multiplier(24)  # 2 years
        assert multiplier == 1.0
    
    def test_tenure_multiplier_less_than_1_year(self, db_session, sample_rules):
        """Test tenure multiplier for less than 1 year"""
        engine = CommissionRulesEngine(db_session)
        
        multiplier = engine._get_tenure_multiplier(6)  # 6 months
        assert multiplier == 0.95
    
    def test_default_commission_no_matching_rule(self, db_session):
        """Test default commission when no rule matches"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-005",
            agent_id=1,
            policy_type="vehicle",
            customer_name="Charlie Davis",
            premium_amount=25000,
            tenure_months=12
        )
        
        commission = engine.calculate_commission(policy)
        
        # Expected: 25000 * 0.05 * 1.0 = 1250 (default 5%)
        assert commission == 1250.0
    
    def test_rule_matching_by_premium_range(self, db_session, sample_rules):
        """Test that correct rule is selected based on premium range"""
        engine = CommissionRulesEngine(db_session)
        
        # Test low premium - should match standard rule
        policy1 = Policy(
            policy_number="POL-006",
            agent_id=1,
            policy_type="life",
            customer_name="Test User 1",
            premium_amount=50000,
            tenure_months=12
        )
        
        rule1 = engine._find_matching_rule(policy1)
        assert rule1.rule_name == "Life Insurance - Standard"
        
        # Test high premium - should match premium rule
        policy2 = Policy(
            policy_number="POL-007",
            agent_id=1,
            policy_type="life",
            customer_name="Test User 2",
            premium_amount=150000,
            tenure_months=12
        )
        
        rule2 = engine._find_matching_rule(policy2)
        assert rule2.rule_name == "Life Insurance - Premium"
    
    def test_inactive_rule_not_matched(self, db_session):
        """Test that inactive rules are not matched"""
        # Create inactive rule
        inactive_rule = CommissionRule(
            rule_name="Inactive Rule",
            policy_type="life",
            min_premium=0,
            max_premium=None,
            min_tenure=0,
            max_tenure=None,
            commission_rate=15.0,
            flat_bonus=2000,
            is_active=False
        )
        db_session.add(inactive_rule)
        db_session.commit()
        
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-008",
            agent_id=1,
            policy_type="life",
            customer_name="Test User",
            premium_amount=50000,
            tenure_months=12
        )
        
        # Should return default commission since active rule doesn't exist
        commission = engine.calculate_commission(policy)
        
        # Default: 50000 * 0.05 * 1.0 = 2500
        assert commission == 2500.0
    
    def test_premium_range_boundaries(self, db_session):
        """Test premium range boundary matching"""
        # Create rule with specific range
        rule = CommissionRule(
            rule_name="Test Range Rule",
            policy_type="test",
            min_premium=10000,
            max_premium=50000,
            min_tenure=12,
            max_tenure=None,
            commission_rate=10.0,
            flat_bonus=0,
            is_active=True
        )
        db_session.add(rule)
        db_session.commit()
        
        engine = CommissionRulesEngine(db_session)
        
        # Test exactly at min
        assert engine._matches_premium_range(10000, rule) == True
        
        # Test exactly at max
        assert engine._matches_premium_range(50000, rule) == True
        
        # Test below min
        assert engine._matches_premium_range(9999, rule) == False
        
        # Test above max
        assert engine._matches_premium_range(50001, rule) == False
        
        # Test in range
        assert engine._matches_premium_range(30000, rule) == True
    
    def test_tenure_range_boundaries(self, db_session):
        """Test tenure range boundary matching"""
        rule = CommissionRule(
            rule_name="Test Tenure Rule",
            policy_type="test",
            min_premium=0,
            max_premium=None,
            min_tenure=12,
            max_tenure=60,
            commission_rate=10.0,
            flat_bonus=0,
            is_active=True
        )
        db_session.add(rule)
        db_session.commit()
        
        engine = CommissionRulesEngine(db_session)
        
        # Test exactly at min
        assert engine._matches_tenure_range(12, rule) == True
        
        # Test exactly at max
        assert engine._matches_tenure_range(60, rule) == True
        
        # Test below min
        assert engine._matches_tenure_range(11, rule) == False
        
        # Test above max
        assert engine._matches_tenure_range(61, rule) == False
        
        # Test in range
        assert engine._matches_tenure_range(36, rule) == True
    
    def test_commission_calculation_precision(self, db_session, sample_rules):
        """Test that commission amounts are rounded to 2 decimal places"""
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-009",
            agent_id=1,
            policy_type="life",
            customer_name="Test User",
            premium_amount=33333.33,
            tenure_months=12
        )
        
        commission = engine.calculate_commission(policy)
        
        # Check that result has max 2 decimal places
        assert commission == round(commission, 2)
    
    def test_highest_rate_rule_selected(self, db_session):
        """Test that when multiple rules match, highest rate is selected"""
        # Create two matching rules with different rates
        rule1 = CommissionRule(
            rule_name="Rule 1",
            policy_type="life",
            min_premium=0,
            max_premium=None,
            min_tenure=12,
            max_tenure=None,
            commission_rate=10.0,
            flat_bonus=0,
            is_active=True
        )
        rule2 = CommissionRule(
            rule_name="Rule 2",
            policy_type="life",
            min_premium=0,
            max_premium=None,
            min_tenure=12,
            max_tenure=None,
            commission_rate=12.0,
            flat_bonus=0,
            is_active=True
        )
        db_session.add(rule1)
        db_session.add(rule2)
        db_session.commit()
        
        engine = CommissionRulesEngine(db_session)
        
        policy = Policy(
            policy_number="POL-010",
            agent_id=1,
            policy_type="life",
            customer_name="Test User",
            premium_amount=50000,
            tenure_months=12
        )
        
        matched_rule = engine._find_matching_rule(policy)
        assert matched_rule.commission_rate == 12.0  # Higher rate


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
