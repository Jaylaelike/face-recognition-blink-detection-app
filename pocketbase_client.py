"""
PocketBase Client Wrapper for Face Recognition System
Handles all database operations with PocketBase server
"""

import os
from pocketbase import PocketBase
from pocketbase.client import FileUpload
import json
import numpy as np
from typing import List, Dict, Optional
import io
from PIL import Image

# Internal URL for server-to-server communication (Docker network)
POCKETBASE_URL = os.environ.get("POCKETBASE_URL", "http://127.0.0.1:8080")

# Public URL for browser access (external)
POCKETBASE_PUBLIC_URL = os.environ.get("POCKETBASE_PUBLIC_URL", "http://localhost:8080")


class FaceRecognitionDB:
    def __init__(self, url: str = None, public_url: str = None):
        """Initialize PocketBase client"""
        self.url = url or POCKETBASE_URL
        self.public_url = public_url or POCKETBASE_PUBLIC_URL
        self.client = PocketBase(self.url)
        self.users_collection = "face_users"  # Custom collection for face recognition users
        self.images_collection = "face_images"  # Custom collection for face images
        print(f"📦 PocketBase client initialized:")
        print(f"   Internal URL: {self.url}")
        print(f"   Public URL: {self.public_url}")
        
    def create_user(self, username: str) -> Dict:
        """Create a new user if not exists"""
        try:
            # Check if user already exists
            existing = self.client.collection(self.users_collection).get_list(
                1, 1, {"filter": f'username="{username}"'}
            )
            
            if existing.total_items > 0:
                return existing.items[0].__dict__
            
            # Create new user
            user_data = {"username": username}
            result = self.client.collection(self.users_collection).create(user_data)
            return result.__dict__
        except Exception as e:
            print(f"Error creating user: {e}")
            raise
    
    def save_face_image(self, username: str, image_bytes: bytes, encoding: np.ndarray, filename: str = "face.jpg") -> Dict:
        """Save face image and encoding to PocketBase"""
        try:
            # Ensure user exists
            user = self.create_user(username)
            user_id = user.get('id')
            
            # Prepare image file
            file_upload = FileUpload(filename, image_bytes)
            
            # Prepare data
            data = {
                "user_id": user_id,
                "username": username,
                "image": file_upload,
                "encoding": json.dumps(encoding.tolist())  # Convert numpy array to JSON
            }
            
            # Create image record
            result = self.client.collection(self.images_collection).create(data)
            return result.__dict__
        except Exception as e:
            print(f"Error saving face image: {e}")
            raise
    
    def get_all_encodings(self) -> Dict[str, List]:
        """Get all face encodings from database"""
        try:
            # Get all images with encodings
            images = self.client.collection(self.images_collection).get_full_list()
            
            encodings = []
            names = []
            
            for img in images:
                img_dict = img.__dict__
                encoding_json = img_dict.get('encoding')
                username = img_dict.get('username')
                
                if encoding_json and username:
                    # Convert JSON back to numpy array
                    encoding = np.array(json.loads(encoding_json))
                    encodings.append(encoding)
                    names.append(username)
            
            return {
                "encodings": encodings,
                "names": names
            }
        except Exception as e:
            print(f"Error getting encodings: {e}")
            return {"encodings": [], "names": []}
    
    def get_all_users(self) -> List[Dict]:
        """Get all users with their image count"""
        try:
            users = self.client.collection(self.users_collection).get_full_list()
            
            result = []
            for user in users:
                user_dict = user.__dict__
                username = user_dict.get('username')
                user_id = user_dict.get('id')
                
                # Get image count for user
                images = self.client.collection(self.images_collection).get_list(
                    1, 1, {"filter": f'user_id="{user_id}"'}
                )
                
                # Get first image URL if exists (use public URL for browser access)
                image_url = None
                if images.total_items > 0:
                    first_image = images.items[0].__dict__
                    image_filename = first_image.get('image')
                    record_id = first_image.get('id')
                    if image_filename:
                        image_url = f"{self.public_url}/api/files/{self.images_collection}/{record_id}/{image_filename}"
                
                result.append({
                    "username": username,
                    "user_id": user_id,
                    "image_count": images.total_items,
                    "image_url": image_url
                })
            
            return result
        except Exception as e:
            print(f"Error getting users: {e}")
            return []
    
    def delete_user(self, username: str) -> bool:
        """Delete user and all their images"""
        try:
            # Find user
            users = self.client.collection(self.users_collection).get_list(
                1, 1, {"filter": f'username="{username}"'}
            )
            
            if users.total_items == 0:
                return False
            
            user_id = users.items[0].__dict__.get('id')
            
            # Delete all images for this user (files will be auto-deleted)
            images = self.client.collection(self.images_collection).get_full_list(
                query_params={"filter": f'user_id="{user_id}"'}
            )
            
            for img in images:
                self.client.collection(self.images_collection).delete(img.__dict__.get('id'))
            
            # Delete user
            self.client.collection(self.users_collection).delete(user_id)
            
            return True
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
    
    def get_user_images(self, username: str) -> List[Dict]:
        """Get all images for a specific user"""
        try:
            images = self.client.collection(self.images_collection).get_full_list(
                query_params={"filter": f'username="{username}"'}
            )
            
            result = []
            for img in images:
                img_dict = img.__dict__
                image_filename = img_dict.get('image')
                record_id = img_dict.get('id')
                
                if image_filename:
                    # Use public URL for browser access
                    image_url = f"{self.public_url}/api/files/{self.images_collection}/{record_id}/{image_filename}"
                    result.append({
                        "id": record_id,
                        "image_url": image_url,
                        "created": img_dict.get('created')
                    })
            
            return result
        except Exception as e:
            print(f"Error getting user images: {e}")
            return []


# Global instance
db = FaceRecognitionDB()
