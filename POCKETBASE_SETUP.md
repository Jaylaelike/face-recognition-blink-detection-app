# PocketBase Setup Guide - FIXED

## 🔧 Quick Fix for 403 Error

The error occurs because PocketBase collections haven't been created yet or don't have the correct permissions.

## ✅ SOLUTION: Manual Import (Easiest Method)

### Step 1: Open PocketBase Admin UI
1. Make sure PocketBase is running
2. Open in your browser: **http://127.0.0.1:8080/_/**
3. Login with your admin credentials

### Step 2: Import Collections
1. In the admin UI, go to **Settings** (gear icon) → **Import collections**
2. **Copy the entire content** from the file: `pb_collections_schema.json`
3. **Paste** it into the import text area
4. Click **"Import"** button
5. You should see two new collections: `face_users` and `face_images`

### Step 3: Verify Permissions
After import, click on each collection and verify the **API Rules** tab shows:
- **List rule:** empty (allows public access)
- **View rule:** empty (allows public access)  
- **Create rule:** empty (allows public access)
- **Update rule:** empty (allows public access)
- **Delete rule:** empty (allows public access)

### Step 4: Test Registration
Now try registering a user with an image - the 403 error should be gone!

---

## 📋 Manual Setup (Alternative Method)

If you prefer to create collections manually:

### Collection 1: `face_users`
- **Type:** Base Collection
- **Fields:**
  - `username` - Text (Required, Unique)
- **API Rules:** All set to empty `""`

### Collection 2: `face_images`
- **Type:** Base Collection
- **Fields:**
  - `user_id` - Text (Required)
  - `username` - Text (Required)
  - `image` - File (Required, Max: 5MB, Types: image/jpeg, image/png, image/jpg)
  - `encoding` - JSON (Required)
- **API Rules:** All set to empty `""`

---

## 🔍 Collection Schema Reference

The complete schema is available in: `pb_collections_schema.json`

You can also copy the JSON below for quick import:

```json
[
  {
    "id": "pbc_1687630980",
    "listRule": "",
    "viewRule": "",
    "createRule": "",
    "updateRule": "",
    "deleteRule": "",
    "name": "face_images",
    "type": "base",
    "fields": [
      {
        "autogeneratePattern": "[a-z0-9]{15}",
        "hidden": false,
        "id": "text3208210256",
        "max": 15,
        "min": 15,
        "name": "id",
        "pattern": "^[a-z0-9]+$",
        "presentable": false,
        "primaryKey": true,
        "required": true,
        "system": true,
        "type": "text"
      },
      {
        "autogeneratePattern": "",
        "hidden": false,
        "id": "text2809058197",
        "max": 0,
        "min": 0,
        "name": "user_id",
        "pattern": "",
        "presentable": false,
        "primaryKey": false,
        "required": true,
        "system": false,
        "type": "text"
      },
      {
        "autogeneratePattern": "",
        "hidden": false,
        "id": "text4166911607",
        "max": 0,
        "min": 0,
        "name": "username",
        "pattern": "",
        "presentable": false,
        "primaryKey": false,
        "required": true,
        "system": false,
        "type": "text"
      },
      {
        "hidden": false,
        "id": "file3309110367",
        "maxSelect": 1,
        "maxSize": 0,
        "mimeTypes": [
          "image/png",
          "image/jpeg"
        ],
        "name": "image",
        "presentable": false,
        "protected": false,
        "required": true,
        "system": false,
        "thumbs": [],
        "type": "file"
      },
      {
        "hidden": false,
        "id": "json1749612879",
        "maxSize": 0,
        "name": "encoding",
        "presentable": false,
        "required": true,
        "system": false,
        "type": "json"
      },
      {
        "hidden": false,
        "id": "autodate2990389176",
        "name": "created",
        "onCreate": true,
        "onUpdate": false,
        "presentable": false,
        "system": false,
        "type": "autodate"
      },
      {
        "hidden": false,
        "id": "autodate3332085495",
        "name": "updated",
        "onCreate": true,
        "onUpdate": true,
        "presentable": false,
        "system": false,
        "type": "autodate"
      }
    ],
    "indexes": [],
    "system": false
  },
  {
    "id": "pbc_575182330",
    "listRule": "",
    "viewRule": "",
    "createRule": "",
    "updateRule": "",
    "deleteRule": "",
    "name": "face_users",
    "type": "base",
    "fields": [
      {
        "autogeneratePattern": "[a-z0-9]{15}",
        "hidden": false,
        "id": "text3208210256",
        "max": 15,
        "min": 15,
        "name": "id",
        "pattern": "^[a-z0-9]+$",
        "presentable": false,
        "primaryKey": true,
        "required": true,
        "system": true,
        "type": "text"
      },
      {
        "autogeneratePattern": "",
        "hidden": false,
        "id": "text4166911607",
        "max": 0,
        "min": 0,
        "name": "username",
        "pattern": "",
        "presentable": false,
        "primaryKey": false,
        "required": true,
        "system": false,
        "type": "text"
      },
      {
        "hidden": false,
        "id": "autodate2990389176",
        "name": "created",
        "onCreate": true,
        "onUpdate": false,
        "presentable": false,
        "system": false,
        "type": "autodate"
      },
      {
        "hidden": false,
        "id": "autodate3332085495",
        "name": "updated",
        "onCreate": true,
        "onUpdate": true,
        "presentable": false,
        "system": false,
        "type": "autodate"
      }
    ],
    "indexes": [
      "CREATE UNIQUE INDEX `idx_Sk86LCCOgB` ON `face_users` (`username`)"
    ],
    "system": false
  }
]
```

---

## 📝 Notes

- **Empty rules (`""`)** = Public access (good for development/testing)
- For production, add authentication rules like `@request.auth.id != ""`
- The collections `face_users` and `face_images` are custom base collections, NOT PocketBase's auth `users` collection
