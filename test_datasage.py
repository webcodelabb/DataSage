#!/usr/bin/env python3
"""
Test script for DATASAGE
"""
import os
import sys
import json
import requests
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_health_check(base_url="http://localhost:8000"):
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_data_sources(base_url="http://localhost:8000"):
    """Test data sources endpoint"""
    print("🔍 Testing data sources...")
    try:
        response = requests.get(f"{base_url}/data-sources")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['count']} data sources")
            for source in data['data_sources']:
                print(f"   - {source}")
            return True
        else:
            print(f"❌ Data sources failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Data sources error: {e}")
        return False

def test_ask_question(base_url="http://localhost:8000"):
    """Test asking a question"""
    print("🔍 Testing question asking...")
    try:
        question_data = {
            "question": "Which product had the highest revenue?",
            "session_id": "test_session_001",
            "data_source": "sample_sales.csv"
        }
        
        response = requests.post(
            f"{base_url}/ask",
            json=question_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Question answered successfully")
            print(f"   Answer: {result['answer'][:100]}...")
            print(f"   Confidence: {result['confidence']}")
            print(f"   Data source: {result['data_source']}")
            return True
        else:
            print(f"❌ Question failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Question error: {e}")
        return False

def test_session_history(base_url="http://localhost:8000"):
    """Test session history"""
    print("🔍 Testing session history...")
    try:
        response = requests.get(f"{base_url}/session/test_session_001/history")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Session history retrieved")
            print(f"   Messages: {len(data['history'])}")
            return True
        else:
            print(f"❌ Session history failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Session history error: {e}")
        return False

def test_visualization(base_url="http://localhost:8000"):
    """Test visualization endpoint"""
    print("🔍 Testing visualization...")
    try:
        viz_params = {
            "chart_type": "bar",
            "data_source": "sample_sales.csv",
            "x_col": "product",
            "y_col": "revenue",
            "title": "Revenue by Product"
        }
        
        response = requests.post(f"{base_url}/visualize", params=viz_params)
        
        if response.status_code == 200:
            result = response.json()
            if "visualization" in result:
                print("✅ Visualization created successfully")
                print(f"   Chart type: {result.get('chart_type', 'unknown')}")
                return True
            else:
                print("❌ No visualization in response")
                return False
        else:
            print(f"❌ Visualization failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Visualization error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧠 DATASAGE Test Suite")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Check if server is running
    if not test_health_check(base_url):
        print("\n❌ Server is not running. Please start the server first:")
        print("   uvicorn main:app --reload")
        return
    
    print("\n" + "=" * 50)
    
    # Run tests
    tests = [
        test_data_sources,
        test_ask_question,
        test_session_history,
        test_visualization
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test(base_url):
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! DATASAGE is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()
