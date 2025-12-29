#!/usr/bin/env python3
"""
PocketBase Setup Checker
Verifies if collections exist and have correct permissions
"""

import requests
import sys

POCKETBASE_URL = "http://127.0.0.1:8080"

def check_pocketbase():
    """Check if PocketBase is running"""
    try:
        response = requests.get(f"{POCKETBASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ PocketBase is running")
            return True
        else:
            print("❌ PocketBase is not responding correctly")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to PocketBase at {POCKETBASE_URL}")
        print(f"   Error: {e}")
        return False

def check_collection(collection_name):
    """Check if a collection exists and its permissions"""
    try:
        url = f"{POCKETBASE_URL}/api/collections/{collection_name}"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Collection '{collection_name}' exists")
            print(f"   Type: {data.get('type', 'unknown')}")
            
            # Check API rules
            rules = {
                'listRule': data.get('listRule'),
                'viewRule': data.get('viewRule'),
                'createRule': data.get('createRule'),
                'updateRule': data.get('updateRule'),
                'deleteRule': data.get('deleteRule')
            }
            
            print("   API Rules:")
            for rule_name, rule_value in rules.items():
                if rule_value is None:
                    status = "🔒 RESTRICTED (None)"
                elif rule_value == "":
                    status = "✅ PUBLIC (empty)"
                else:
                    status = f"🔐 CUSTOM ({rule_value})"
                print(f"      {rule_name}: {status}")
            
            # Check if any rules are blocking
            blocking_rules = [k for k, v in rules.items() if v is None]
            if blocking_rules:
                print(f"\n   ⚠️  WARNING: These rules are blocking access: {', '.join(blocking_rules)}")
                print(f"   ❌ This is causing your 403 errors!")
                return False
            else:
                print("   ✅ All rules allow access")
                return True
                
        elif response.status_code == 404:
            print(f"\n❌ Collection '{collection_name}' does NOT exist")
            print("   You need to create it in PocketBase admin UI")
            return False
        else:
            print(f"\n❌ Error checking collection '{collection_name}'")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_create_record():
    """Test if we can create a record (without auth)"""
    try:
        url = f"{POCKETBASE_URL}/api/collections/face_users/records"
        test_data = {"username": "test_user_" + str(int(requests.get(f"{POCKETBASE_URL}/api/health").elapsed.total_seconds() * 1000))}
        
        response = requests.post(url, json=test_data)
        
        if response.status_code in [200, 201]:
            print("\n✅ Successfully created test record (permissions are correct!)")
            # Clean up test record
            record_id = response.json().get('id')
            if record_id:
                requests.delete(f"{url}/{record_id}")
                print("   ✅ Cleaned up test record")
            return True
        elif response.status_code == 403:
            print("\n❌ FAILED to create test record - 403 Forbidden")
            print("   This confirms the createRule is blocking access")
            print(f"   Response: {response.json()}")
            return False
        else:
            print(f"\n⚠️  Unexpected response when creating test record: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error testing record creation: {e}")
        return False

def main():
    print("="*60)
    print("PocketBase Setup Checker")
    print("="*60)
    
    # Check PocketBase connection
    if not check_pocketbase():
        print("\n❌ PocketBase is not running. Please start it first.")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("Checking Collections...")
    print("="*60)
    
    # Check required collections
    collections_ok = True
    for collection in ["face_users", "face_images"]:
        if not check_collection(collection):
            collections_ok = False
    
    # Test creating a record
    print("\n" + "="*60)
    print("Testing Record Creation...")
    print("="*60)
    test_ok = test_create_record()
    
    # Final summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    if collections_ok and test_ok:
        print("✅ Everything is set up correctly!")
        print("   You should be able to register users now.")
    else:
        print("❌ Setup is incomplete. Please follow these steps:")
        print("\n📋 FIX INSTRUCTIONS:")
        print("   1. Open PocketBase Admin: http://127.0.0.1:8080/_/")
        print("   2. Click on 'face_users' collection")
        print("   3. Click on 'API Rules' tab")
        print("   4. For EACH rule (List, View, Create, Update, Delete):")
        print("      - Click the rule")
        print("      - DELETE any existing rule text")
        print("      - Leave it completely EMPTY")
        print("      - Click 'Set rule to empty' if prompted")
        print("   5. Repeat for 'face_images' collection")
        print("   6. Run this script again to verify")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
