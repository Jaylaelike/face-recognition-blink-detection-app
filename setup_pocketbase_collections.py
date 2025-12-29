#!/usr/bin/env python3
"""
Automated PocketBase Collections Setup
Creates the required collections for the face recognition system
"""

import requests
import json
import sys

POCKETBASE_URL = "http://127.0.0.1:8080"

# Collection schemas
COLLECTIONS = [
    {
        "name": "face_users",
        "type": "base",
        "schema": [
            {
                "name": "username",
                "type": "text",
                "required": True,
                "options": {
                    "min": None,
                    "max": None,
                    "pattern": ""
                }
            }
        ],
        "indexes": [
            "CREATE UNIQUE INDEX idx_username ON face_users (username)"
        ],
        "listRule": "",
        "viewRule": "",
        "createRule": "",
        "updateRule": "",
        "deleteRule": ""
    },
    {
        "name": "face_images",
        "type": "base",
        "schema": [
            {
                "name": "user_id",
                "type": "text",
                "required": True,
                "options": {
                    "min": None,
                    "max": None,
                    "pattern": ""
                }
            },
            {
                "name": "username",
                "type": "text",
                "required": True,
                "options": {
                    "min": None,
                    "max": None,
                    "pattern": ""
                }
            },
            {
                "name": "image",
                "type": "file",
                "required": True,
                "options": {
                    "maxSelect": 1,
                    "maxSize": 5242880,
                    "mimeTypes": [
                        "image/jpeg",
                        "image/png",
                        "image/jpg"
                    ],
                    "thumbs": []
                }
            },
            {
                "name": "encoding",
                "type": "json",
                "required": True,
                "options": {}
            }
        ],
        "listRule": "",
        "viewRule": "",
        "createRule": "",
        "updateRule": "",
        "deleteRule": ""
    }
]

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
        print("\n   Please start PocketBase first:")
        print("   ./pocketbase serve")
        return False

def create_collection(collection_data):
    """Create a collection in PocketBase"""
    try:
        # First check if collection exists
        check_url = f"{POCKETBASE_URL}/api/collections/{collection_data['name']}"
        check_response = requests.get(check_url)
        
        if check_response.status_code == 200:
            print(f"ℹ️  Collection '{collection_data['name']}' already exists")
            return True
        
        # Create the collection
        url = f"{POCKETBASE_URL}/api/collections"
        response = requests.post(url, json=collection_data)
        
        if response.status_code in [200, 201]:
            print(f"✅ Created collection: {collection_data['name']}")
            return True
        else:
            print(f"❌ Failed to create collection '{collection_data['name']}'")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error creating collection '{collection_data['name']}': {e}")
        return False

def main():
    print("=== PocketBase Collections Setup ===\n")
    
    # Check PocketBase connection
    if not check_pocketbase():
        sys.exit(1)
    
    print("\n📦 Creating collections...\n")
    
    success_count = 0
    for collection in COLLECTIONS:
        if create_collection(collection):
            success_count += 1
    
    print(f"\n{'='*40}")
    if success_count == len(COLLECTIONS):
        print("✅ All collections set up successfully!")
        print(f"\nYou can now use the face recognition system.")
        print("The following collections are ready:")
        print("  - face_users")
        print("  - face_images")
    else:
        print(f"⚠️  Setup incomplete: {success_count}/{len(COLLECTIONS)} collections created")
        print("\n🔧 Manual Setup Required:")
        print(f"   1. Open PocketBase admin: {POCKETBASE_URL}/_/")
        print("   2. Login with your admin credentials")
        print("   3. Go to Settings → Import collections")
        print("   4. Copy the JSON from POCKETBASE_SETUP.md")
        print("   5. Click Import")
    
    print(f"{'='*40}\n")

if __name__ == "__main__":
    main()
