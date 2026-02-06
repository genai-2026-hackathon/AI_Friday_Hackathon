"""
Test Suite for Admin AI Chatbot
Run with: python test_chatbot.py
"""

import sys
from agent import classify_intent, validate_and_enhance_sql, clean_answer
from db_reader import validate_sql, check_database_connection


def test_intent_classification():
    """Test intent classification"""
    print("\n=== Testing Intent Classification ===")
    
    test_cases = [
        ("How many agents do we have?", "COUNT"),
        ("Who are the top performers?", "TOP_PERFORMERS"),
        ("Show me agent details", "AGENT_INFO"),
        ("What's the total commission?", "COMMISSION_INFO"),
    ]
    
    for question, expected in test_cases:
        intent = classify_intent(question)
        status = "✓" if intent == expected else "✗"
        print(f"{status} '{question}' -> {intent} (expected: {expected})")


def test_sql_validation():
    """Test SQL validation"""
    print("\n=== Testing SQL Validation ===")
    
    # Valid queries
    valid_queries = [
        "SELECT * FROM agents",
        "SELECT COUNT(*) FROM policies",
        "SELECT a.name FROM agents a JOIN policies p ON a.id = p.agent_id"
    ]
    
    for sql in valid_queries:
        try:
            validate_sql(sql)
            print(f"✓ Valid: {sql[:50]}...")
        except Exception as e:
            print(f"✗ Should be valid but failed: {sql[:50]}... - {e}")
    
    # Invalid queries
    invalid_queries = [
        "DELETE FROM agents",
        "UPDATE policies SET premium = 0",
        "INSERT INTO agents VALUES (1, 'test')",
        "DROP TABLE commissions"
    ]
    
    for sql in invalid_queries:
        try:
            validate_sql(sql)
            print(f"✗ Should be invalid but passed: {sql[:50]}...")
        except Exception as e:
            print(f"✓ Correctly rejected: {sql[:50]}...")


def test_sql_enhancement():
    """Test SQL enhancement for top queries"""
    print("\n=== Testing SQL Enhancement ===")
    
    test_cases = [
        (
            "SELECT * FROM agents",
            "top 5 agents",
            "LIMIT 5"
        ),
        (
            "SELECT * FROM policies",
            "best policies",
            "LIMIT 10"
        ),
    ]
    
    for sql, question, expected_addition in test_cases:
        enhanced = validate_and_enhance_sql(sql, question)
        has_limit = expected_addition in enhanced
        status = "✓" if has_limit else "✗"
        print(f"{status} Enhanced query includes {expected_addition}: {has_limit}")


def test_answer_cleaning():
    """Test answer cleaning"""
    print("\n=== Testing Answer Cleaning ===")
    
    test_cases = [
        (
            "The sql query returned 5 agents from the database table",
            "The returned 5 agents from the"
        ),
        (
            "according to the SELECT statement, there are 10 policies",
            "according to the statement, there are 10 policies"
        ),
    ]
    
    for dirty, expected_contains in test_cases:
        cleaned = clean_answer(dirty)
        print(f"Original: {dirty}")
        print(f"Cleaned: {cleaned}")
        print()


def test_database_connection():
    """Test database connection"""
    print("\n=== Testing Database Connection ===")
    
    if check_database_connection():
        print("✓ Database connection successful")
    else:
        print("✗ Database connection failed")
        print("Note: This may be expected if database is not set up yet")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*50)
    print("ADMIN AI CHATBOT - TEST SUITE")
    print("="*50)
    
    try:
        test_intent_classification()
    except Exception as e:
        print(f"✗ Intent classification tests failed: {e}")
    
    try:
        test_sql_validation()
    except Exception as e:
        print(f"✗ SQL validation tests failed: {e}")
    
    try:
        test_sql_enhancement()
    except Exception as e:
        print(f"✗ SQL enhancement tests failed: {e}")
    
    try:
        test_answer_cleaning()
    except Exception as e:
        print(f"✗ Answer cleaning tests failed: {e}")
    
    try:
        test_database_connection()
    except Exception as e:
        print(f"✗ Database connection test failed: {e}")
    
    print("\n" + "="*50)
    print("TEST SUITE COMPLETED")
    print("="*50 + "\n")


if __name__ == "__main__":
    run_all_tests()
