#!/usr/bin/env python3
"""
Test script for all MatchWise backend endpoints
"""

import requests
import json
import os
from pathlib import Path

# Base URL
BASE_URL = "http://localhost:8000/api/v1"

# Test credentials
TEST_USER = {
    "email": "test@matchwise.com",
    "username": "testuser",
    "password": "Test123456!",
    "full_name": "Test User"
}

# Global variables
token = None
document_id = None
comparison_id = None

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_response(response):
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def test_auth():
    """Test authentication"""
    global token
    
    print_section("1. Testing Authentication")
    
    # Try to register (might already exist)
    print("\n📝 Registering new user...")
    response = requests.post(f"{BASE_URL}/auth/register", json=TEST_USER)
    print_response(response)
    
    # If already exists, that's fine
    if response.status_code == 400:
        print("\n⚠️ User already exists, will try to login...")
    
    # Login
    print("\n🔐 Logging in...")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": TEST_USER["email"],
        "password": TEST_USER["password"]
    })
    print_response(response)
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"\n✅ Got token: {token[:20]}...")
        return True
    
    # If login failed, try to register with different email
    import random
    TEST_USER["email"] = f"test{random.randint(1000, 9999)}@matchwise.com"
    TEST_USER["username"] = f"testuser{random.randint(1000, 9999)}"
    
    print(f"\n📝 Trying with new email: {TEST_USER['email']}...")
    response = requests.post(f"{BASE_URL}/auth/register", json=TEST_USER)
    print_response(response)
    
    if response.status_code in [200, 201]:
        # Try login again
        print("\n🔐 Logging in with new account...")
        response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        })
        print_response(response)
        
        if response.status_code == 200:
            token = response.json()["access_token"]
            print(f"\n✅ Got token: {token[:20]}...")
            return True
    
    return False

def test_upload():
    """Test upload endpoints"""
    global document_id
    
    print_section("2. Testing Upload Endpoints")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Upload text
    print("\n📄 Uploading text document...")
    resume_text = """
    John Doe
    Software Engineer
    Email: john@example.com
    Phone: +1234567890
    
    Experience:
    - Senior Developer at Tech Corp (2020-2023)
    - Software Engineer at StartupXYZ (2018-2020)
    
    Skills: Python, FastAPI, React, PostgreSQL, Docker
    
    Education:
    BS in Computer Science, MIT, 2018
    """
    
    response = requests.post(
        f"{BASE_URL}/upload/text",
        json={
            "text": resume_text,
            "title": "My Resume",
            "description": "Software Engineer Resume"
        },
        headers=headers
    )
    print_response(response)
    
    if response.status_code == 200:
        document_id = response.json()["document_id"]
        print(f"\n✅ Document uploaded: {document_id}")
        return True
    return False

def test_detection():
    """Test detection endpoints"""
    print_section("3. Testing Detection Endpoints")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get supported types
    print("\n📋 Getting supported types...")
    response = requests.get(f"{BASE_URL}/detection/types", headers=headers)
    print_response(response)
    
    # Analyze document
    print("\n🔍 Analyzing document...")
    response = requests.post(
        f"{BASE_URL}/detection/analyze",
        json={"document_id": document_id},
        headers=headers
    )
    print_response(response)
    
    # Get suggestions
    print("\n💡 Getting comparison suggestions...")
    response = requests.post(
        f"{BASE_URL}/detection/suggest",
        json={"document_id": document_id},
        headers=headers
    )
    print_response(response)
    
    if response.status_code == 200:
        print("\n✅ Detection successful")
        return True
    return False

def test_comparison():
    """Test comparison endpoints"""
    global comparison_id
    
    print_section("4. Testing Comparison Endpoints")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create comparison
    print("\n🆕 Creating comparison...")
    response = requests.post(
        f"{BASE_URL}/comparison/create",
        json={
            "user_document_id": document_id,
            "domain_type": "resume",
            "comparison_type": "job_match"
        },
        headers=headers
    )
    print_response(response)
    
    if response.status_code == 200:
        comparison_id = response.json()["comparison_id"]
        print(f"\n✅ Comparison created: {comparison_id}")
    else:
        return False
    
    # Add comparison items
    print("\n➕ Adding job descriptions to compare...")
    job1 = {
        "attributes": {
            "title": "Senior Python Developer",
            "company": "Tech Corp",
            "location": "San Francisco, CA",
            "skills_required": ["Python", "FastAPI", "PostgreSQL", "Docker"],
            "experience_required": "5+ years",
            "salary_range": "$120k-$160k"
        }
    }
    
    job2 = {
        "attributes": {
            "title": "Full Stack Developer",
            "company": "Startup Inc",
            "location": "Remote",
            "skills_required": ["Python", "React", "PostgreSQL"],
            "experience_required": "3+ years",
            "salary_range": "$100k-$130k"
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/comparison/{comparison_id}/add-items",
        json={
            "comparison_id": comparison_id,
            "items": [job1, job2]
        },
        headers=headers
    )
    print_response(response)
    
    # Run analysis
    print("\n⚙️ Running AI analysis...")
    response = requests.post(
        f"{BASE_URL}/comparison/{comparison_id}/analyze",
        headers=headers
    )
    print_response(response)
    
    # Check status
    print("\n📊 Checking status...")
    response = requests.get(
        f"{BASE_URL}/comparison/{comparison_id}/status",
        headers=headers
    )
    print_response(response)
    
    # Get results
    print("\n📈 Getting results...")
    response = requests.get(
        f"{BASE_URL}/comparison/{comparison_id}/results",
        headers=headers
    )
    print_response(response)
    
    if response.status_code == 200:
        results = response.json()["results"]
        if len(results) > 0:
            # Record swipe action
            print("\n👍 Recording swipe action (shortlist)...")
            response = requests.post(
                f"{BASE_URL}/comparison/{comparison_id}/swipe",
                json={
                    "comparison_id": comparison_id,
                    "item_id": results[0]["item_id"],
                    "action": "shortlist"
                },
                headers=headers
            )
            print_response(response)
        
        print("\n✅ Comparison successful")
        return True
    return False

def test_results():
    """Test results endpoints"""
    print_section("5. Testing Results Endpoints")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get shortlist
    print("\n⭐ Getting shortlist...")
    response = requests.get(f"{BASE_URL}/results/shortlist", headers=headers)
    print_response(response)
    
    # Get history
    print("\n📚 Getting history...")
    response = requests.get(f"{BASE_URL}/results/history", headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("\n✅ Results endpoints working")
        return True
    return False

def test_documents_list():
    """Test getting documents list"""
    print_section("6. Testing Document List")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📋 Getting documents list...")
    response = requests.get(f"{BASE_URL}/upload/documents", headers=headers)
    print_response(response)
    
    if response.status_code == 200:
        print("\n✅ Documents list working")
        return True
    return False

def main():
    print("\n🚀 MatchWise Backend API Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Authentication", test_auth()))
    
    if token:
        results.append(("Upload", test_upload()))
        
        if document_id:
            results.append(("Detection", test_detection()))
            results.append(("Comparison", test_comparison()))
            results.append(("Results", test_results()))
            results.append(("Document List", test_documents_list()))
    
    # Print summary
    print_section("📊 Test Summary")
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name:20s}: {status}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()
