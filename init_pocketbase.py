#!/usr/bin/env python3
"""
PocketBase Initialization Script
Creates the required collections for the Face Recognition System

Run this after starting PocketBase for the first time:
    python init_pocketbase.py

Or with custom URL:
    POCKETBASE_URL=http://localhost:8080 python init_pocketbase.py
"""

import os
import sys
import time
import requests
import json

# Configuration
POCKETBASE_URL = os.environ.get("POCKETBASE_URL", "http://127.0.0.1:8080")
ADMIN_EMAIL = os.environ.get("POCKETBASE_ADMIN_EMAIL", "admin@facerecognition.local")
ADMIN_PASSWORD = os.environ.get("POCKETBASE_ADMIN_PASSWORD", "admin123456")

# Collection schemas
FACE_USERS_SCHEMA = {
    "name": "face_users",
    "type": "base",
    "schema": [
        {
            "name": "username",
            "type": "text",
            "required": True,
            "options": {
                "min": 1,
                "max": 100
            }
        }
    ],
    "listRule": "",
    "viewRule": "",
    "createRule": "",
    "updateRule": "",
    "deleteRule": ""
}

FACE_IMAGES_SCHEMA = {
    "name": "face_images",
    "type": "base",
    "schema": [
        {
            "name": "user_id",
            "type": "text",
            "required": True
        },
        {
            "name": "username",
            "type": "text",
            "required": True,
            "options": {
                "min": 1,
                "max": 100
            }
        },
        {
            "name": "image",
            "type": "file",
            "required": True,
            "options": {
                "maxSelect": 1,
                "maxSize": 10485760,
                "mimeTypes": [
                    "image/jpeg",
                    "image/png",
                    "image/gif",
                    "image/webp"
                ]
            }
        },
        {
            "name": "encoding",
            "type": "json",
            "required": True
        }
    ],
    "listRule": "",
    "viewRule": "",
    "createRule": "",
    "updateRule": "",
    "deleteRule": ""
}


def wait_for_pocketbase(max_retries=30, delay=2):
    """Wait for PocketBase to be ready"""
    print(f"⏳ Waiting for PocketBase at {POCKETBASE_URL}...")
    
    for i in range(max_retries):
        try:
            response = requests.get(f"{POCKETBASE_URL}/api/health", timeout=5)
            if response.status_code == 200:
                print("✅ PocketBase is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        
        print(f"   Attempt {i+1}/{max_retries}...")
        time.sleep(delay)
    
    print("❌ PocketBase is not responding")
    return False


def create_admin_if_needed():
    """Create admin account if it doesn't exist"""
    print("\n📋 Checking admin account...")
    
    try:
        # Try to authenticate
        response = requests.post(
            f"{POCKETBASE_URL}/api/admins/auth-with-password",
            json={
                "identity": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Admin authenticated: {ADMIN_EMAIL}")
            return data.get("token")
        
        # If auth fails, try to create admin (only works on first setup)
        print("⚠️  Admin auth failed, attempting to create...")
        
        response = requests.post(
            f"{POCKETBASE_URL}/api/admins",
            json={
                "email": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD,
                "passwordConfirm": ADMIN_PASSWORD
            }
        )
        
        if response.status_code in [200, 201]:
            print(f"✅ Admin created: {ADMIN_EMAIL}")
            # Now authenticate
            response = requests.post(
                f"{POCKETBASE_URL}/api/admins/auth-with-password",
                json={
                    "identity": ADMIN_EMAIL,
                    "password": ADMIN_PASSWORD
                }
            )
            if response.status_code == 200:
                return response.json().get("token")
        
        print(f"❌ Could not create/authenticate admin: {response.text}")
        return None
        
    except Exception as e:
        print(f"❌ Error with admin: {e}")
        return None


def collection_exists(token, collection_name):
    """Check if a collection exists"""
    try:
        response = requests.get(
            f"{POCKETBASE_URL}/api/collections/{collection_name}",
            headers={"Authorization": token}
        )
        return response.status_code == 200
    except:
        return False


def create_collection(token, schema):
    """Create a collection"""
    collection_name = schema["name"]
    
    if collection_exists(token, collection_name):
        print(f"   ℹ️  Collection '{collection_name}' already exists")
        return True
    
    try:
        response = requests.post(
            f"{POCKETBASE_URL}/api/collections",
            headers={
                "Authorization": token,
                "Content-Type": "application/json"
            },
            json=schema
        )
        
        if response.status_code in [200, 201]:
            print(f"   ✅ Created collection: {collection_name}")
            return True
        else:
            print(f"   ❌ Failed to create '{collection_name}': {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error creating '{collection_name}': {e}")
        return False


def init_collections(token):
    """Initialize all required collections"""
    print("\n📦 Initializing collections...")
    
    success = True
    
    # Create face_users first (face_images depends on it)
    if not create_collection(token, FACE_USERS_SCHEMA):
        success = False
    
    # Create face_images
    if not create_collection(token, FACE_IMAGES_SCHEMA):
        success = False
    
    return success


def verify_setup():
    """Verify the setup is complete"""
    print("\n🔍 Verifying setup...")
    
    try:
        # Check collections endpoint
        response = requests.get(f"{POCKETBASE_URL}/api/collections")
        
        if response.status_code == 200:
            collections = response.json().get("items", [])
            collection_names = [c.get("name") for c in collections]
            
            required = ["face_users", "face_images"]
            missing = [c for c in required if c not in collection_names]
            
            if not missing:
                print("✅ All collections are set up correctly!")
                return True
            else:
                print(f"❌ Missing collections: {missing}")
                return False
        else:
            print(f"❌ Could not verify collections: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Verification error: {e}")
        return False


def main():
    print("="*60)
    print("🚀 PocketBase Initialization for Face Recognition System")
    print("="*60)
    print(f"\nPocketBase URL: {POCKETBASE_URL}")
    print(f"Admin Email: {ADMIN_EMAIL}")
    
    # Wait for PocketBase
    if not wait_for_pocketbase():
        print("\n❌ Failed: PocketBase is not available")
        print("   Make sure PocketBase is running:")
        print("   - Docker: docker-compose up pocketbase")
        print("   - Local: ./pocketbase serve")
        sys.exit(1)
    
    # Create/authenticate admin
    token = create_admin_if_needed()
    if not token:
        print("\n❌ Failed: Could not authenticate as admin")
        print("   You may need to create an admin manually at:")
        print(f"   {POCKETBASE_URL}/_/")
        sys.exit(1)
    
    # Initialize collections
    if not init_collections(token):
        print("\n❌ Failed: Could not create all collections")
        sys.exit(1)
    
    # Verify setup
    if not verify_setup():
        print("\n⚠️  Warning: Verification failed, but collections may still work")
    
    print("\n" + "="*60)
    print("🎉 PocketBase initialization complete!")
    print("="*60)
    print(f"\n📌 Admin Panel: {POCKETBASE_URL}/_/")
    print(f"📌 API Base: {POCKETBASE_URL}/api/")
    print(f"\n📋 Collections created:")
    print("   - face_users: Stores user information")
    print("   - face_images: Stores face images and encodings")
    print("\n🚀 You can now start the Face Recognition API:")
    print("   docker-compose up face-recognition")
    print("   # or")
    print("   python main.py")


if __name__ == "__main__":
    main()
