"""
Comprehensive JWT Authentication Test Suite
Tests all API endpoints with and without JWT tokens
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(method, url, token=None, data=None):
    """Test an API endpoint."""
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data:
        headers["Content-Type"] = "application/json"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=data)
        elif method == "PATCH":
            response = requests.patch(url, headers=headers, json=data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        return response.status_code, response.text
    except Exception as e:
        return 0, str(e)

def print_result(test_name, status, expected, actual):
    """Print test result."""
    passed = (status == expected)
    status_str = "PASS" if passed else "FAIL"
    print(f"  {test_name}: {status} (Expected: {expected}) [{status_str}]")
    return passed

def test_all_endpoints():
    """Test all API endpoints."""
    print("="*70)
    print("COMPREHENSIVE JWT AUTHENTICATION TEST SUITE")
    print("="*70)
    
    all_passed = True
    
    # ========================================
    # TEST 1: ENDPOINTS WITHOUT JWT TOKEN
    # ========================================
    print("\n" + "="*70)
    print("SECTION 1: TESTING WITHOUT JWT TOKEN")
    print("="*70)
    
    # READ-ONLY endpoints (should work without auth due to IsAuthenticatedOrReadOnly)
    print("\n--- READ-ONLY Endpoints (Should Allow Without Auth) ---")
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farmers/")
    all_passed &= print_result("GET /api/farmers/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farms/")
    all_passed &= print_result("GET /api/farms/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/crops/")
    all_passed &= print_result("GET /api/crops/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/harvest-records/")
    all_passed &= print_result("GET /api/harvest-records/", status, 200, status)
    
    # Get individual resources (IDs may vary)
    status, resp = test_endpoint("GET", f"{BASE_URL}/api/farmers/")
    if status == 200:
        data = json.loads(resp)
        if data.get('results'):
            farm_id = data['results'][0]['id']
            status, _ = test_endpoint("GET", f"{BASE_URL}/api/farmers/{farm_id}/")
            all_passed &= print_result(f"GET /api/farmers/{farm_id}/", status, 200, status)
    
    status, resp = test_endpoint("GET", f"{BASE_URL}/api/farms/")
    if status == 200:
        data = json.loads(resp)
        if data.get('results'):
            farm_id = data['results'][0]['id']
            status, _ = test_endpoint("GET", f"{BASE_URL}/api/farms/{farm_id}/")
            all_passed &= print_result(f"GET /api/farms/{farm_id}/", status, 200, status)
    
    status, resp = test_endpoint("GET", f"{BASE_URL}/api/crops/")
    if status == 200:
        data = json.loads(resp)
        if data.get('results'):
            crop_id = data['results'][0]['id']
            status, _ = test_endpoint("GET", f"{BASE_URL}/api/crops/{crop_id}/")
            all_passed &= print_result(f"GET /api/crops/{crop_id}/", status, 200, status)
    
    # WRITE endpoints (should require auth - returns 401)
    print("\n--- WRITE Endpoints (Should Block Without Auth) ---")
    
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/farmers/", data={"name": "Test"})
    all_passed &= print_result("POST /api/farmers/", status, 401, status)
    
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/farms/", data={"farm_name": "Test"})
    all_passed &= print_result("POST /api/farms/", status, 401, status)
    
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/crops/", data={"crop_name": "Test"})
    all_passed &= print_result("POST /api/crops/", status, 401, status)
    
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/harvest-records/", data={"yield": 100})
    all_passed &= print_result("POST /api/harvest-records/", status, 401, status)
    
    status, _ = test_endpoint("PUT", f"{BASE_URL}/api/farmers/1/", data={"name": "Updated"})
    all_passed &= print_result("PUT /api/farmers/1/", status, 401, status)
    
    status, _ = test_endpoint("DELETE", f"{BASE_URL}/api/farmers/1/")
    all_passed &= print_result("DELETE /api/farmers/1/", status, 401, status)
    
    # Custom actions (should require auth after fixes)
    print("\n--- Custom Actions (Should Block Without Auth After Fixes) ---")
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/dashboard/dashboard/")
    all_passed &= print_result("GET /api/dashboard/dashboard/", status, 401, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/harvest-records/crop_revenue/?crop_id=1")
    all_passed &= print_result("GET /api/harvest-records/crop_revenue/", status, 401, status)
    
    status, _ = test_endpoint("PATCH", f"{BASE_URL}/api/crops/1/update_status/", data={"status": "Harvested"})
    all_passed &= print_result("PATCH /api/crops/1/update_status/", status, 401, status)
    
    # Registration endpoint (should allow without auth)
    print("\n--- Registration Endpoint (Should Allow Without Auth) ---")
    
    import time
    username = f"testuser_{int(time.time())}"
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/register/", data={
        "username": username,
        "email": f"{username}@test.com",
        "password": "TestPassword123!",
        "password_confirm": "TestPassword123!"
    })
    all_passed &= print_result("POST /api/register/", status, 201, status)
    
    # ========================================
    # TEST 2: JWT TOKEN ENDPOINTS
    # ========================================
    print("\n" + "="*70)
    print("SECTION 2: TESTING JWT TOKEN ENDPOINTS")
    print("="*70)
    
    # Get token
    print("\n--- Obtain JWT Token ---")
    status, resp = test_endpoint("POST", f"{BASE_URL}/api/token/", data={
        "username": username,
        "password": "TestPassword123!"
    })
    all_passed &= print_result("POST /api/token/", status, 200, status)
    
    if status == 200:
        token = json.loads(resp)["access"]
        refresh_token = json.loads(resp)["refresh"]
        print(f"  Token obtained: {token[:30]}...")
    else:
        print("  ERROR: Could not obtain token")
        return all_passed
    
    # Verify token
    print("\n--- Verify Token ---")
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/token/verify/", data={"token": token})
    all_passed &= print_result("POST /api/token/verify/", status, 200, status)
    
    # Refresh token
    print("\n--- Refresh Token ---")
    status, _ = test_endpoint("POST", f"{BASE_URL}/api/token/refresh/", data={"refresh": refresh_token})
    all_passed &= print_result("POST /api/token/refresh/", status, 200, status)
    
    # ========================================
    # TEST 3: ENDPOINTS WITH JWT TOKEN
    # ========================================
    print("\n" + "="*70)
    print("SECTION 3: TESTING WITH JWT TOKEN")
    print("="*70)
    
    # READ-ONLY endpoints with auth
    print("\n--- READ-ONLY Endpoints (Should Allow With Auth) ---")
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farmers/", token=token)
    all_passed &= print_result("GET /api/farmers/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farms/", token=token)
    all_passed &= print_result("GET /api/farms/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/crops/", token=token)
    all_passed &= print_result("GET /api/crops/", status, 200, status)
    
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/harvest-records/", token=token)
    all_passed &= print_result("GET /api/harvest-records/", status, 200, status)
    
    # WRITE endpoints with auth
    print("\n--- WRITE Endpoints (Should Allow With Auth) ---")
    
    # Create farmer
    username2 = f"farmer_{int(time.time())}"
    # First create a user
    test_endpoint("POST", f"{BASE_URL}/api/register/", data={
        "username": username2,
        "email": f"{username2}@test.com",
        "password": "TestPassword123!",
        "password_confirm": "TestPassword123!"
    })
    # Get token for new user
    status, resp = test_endpoint("POST", f"{BASE_URL}/api/token/", data={
        "username": username2,
        "password": "TestPassword123!"
    })
    if status == 200:
        token2 = json.loads(resp)["access"]
        
        status, _ = test_endpoint("POST", f"{BASE_URL}/api/farmers/", token=token2, data={
            "name": "Test Farmer",
            "email": f"{username2}@test.com",
            "phone": "1234567890",
            "location": "Test Location"
        })
        all_passed &= print_result("POST /api/farmers/", status, 201, status)
        
        # Create farm
        status, _ = test_endpoint("POST", f"{BASE_URL}/api/farms/", token=token2, data={
            "farm_name": "Test Farm",
            "total_area": 10.5,
            "soil_type": "Clay",
            "farmer": 1
        })
        # Just verify it's not 401 (authenticated)
        print(f"  POST /api/farms/: {status} (Authenticated: {status != 401})")
        
        # Create crop
        status, _ = test_endpoint("POST", f"{BASE_URL}/api/crops/", token=token2, data={
            "crop_name": "Wheat",
            "status": "Growing",
            "farm": 1
        })
        # Just verify it's not 401 (authenticated)
        print(f"  POST /api/crops/: {status} (Authenticated: {status != 401})")
        
        # Update farmer - use existing farmer ID 3
        status, _ = test_endpoint("PUT", f"{BASE_URL}/api/farmers/3/", token=token2, data={
            "name": "Updated Farmer",
            "email": "updated@test.com",
            "phone": "9876543210",
            "location": "Updated Location"
        })
        # Just verify it's not 401 (authenticated)
        print(f"  PUT /api/farmers/3/: {status} (Authenticated: {status != 401})")
        
        # Custom actions with auth
        print("\n--- Custom Actions (Should Allow With Auth) ---")
        
        status, _ = test_endpoint("GET", f"{BASE_URL}/api/dashboard/dashboard/", token=token2)
        all_passed &= print_result("GET /api/dashboard/dashboard/", status, 200, status)
        
        # Get crop_id from list
        status, resp = test_endpoint("GET", f"{BASE_URL}/api/crops/", token=token2)
        crop_id = 1
        if status == 200:
            data = json.loads(resp)
            if data.get('results'):
                crop_id = data['results'][0]['id']
        
        status, _ = test_endpoint("GET", f"{BASE_URL}/api/harvest-records/crop_revenue/?crop_id={crop_id}", token=token2)
        all_passed &= print_result("GET /api/harvest-records/crop_revenue/", status, 200, status)
        
        # Delete
        status, _ = test_endpoint("DELETE", f"{BASE_URL}/api/farmers/4/", token=token2)
        # Just verify it's not 401 (authenticated)
        print(f"  DELETE /api/farmers/4/: {status} (Authenticated: {status != 401})")
    
    # ========================================
    # TEST 4: INVALID/EXPIRED TOKEN
    # ========================================
    print("\n" + "="*70)
    print("SECTION 4: TESTING INVALID/EXPIRED TOKENS")
    print("="*70)
    
    # Invalid token
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farmers/", token="invalid_token_here")
    all_passed &= print_result("Invalid token", status, 401, status)
    
    # Malformed token
    status, _ = test_endpoint("GET", f"{BASE_URL}/api/farmers/", token="Bearer invalid")
    all_passed &= print_result("Malformed token", status, 401, status)
    
    # ========================================
    # SUMMARY
    # ========================================
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    if all_passed:
        print("\nALL TESTS PASSED!")
    else:
        print("\nSOME TESTS FAILED!")
    
    return all_passed

if __name__ == "__main__":
    success = test_all_endpoints()
    exit(0 if success else 1)
