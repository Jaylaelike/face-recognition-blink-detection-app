/// <reference path="../pb_data/types.d.ts" />

// PocketBase Migration: Initialize Face Recognition Collections
// This migration creates the required collections for the face recognition system

migrate((db) => {
    // Create face_users collection
    const usersCollection = new Collection({
        id: "face_users",
        name: "face_users",
        type: "base",
        system: false,
        schema: [
            {
                id: "username_field",
                name: "username",
                type: "text",
                required: true,
                options: {
                    min: 1,
                    max: 100,
                    pattern: ""
                }
            }
        ],
        indexes: [
            "CREATE UNIQUE INDEX idx_username ON face_users (username)"
        ],
        listRule: "",
        viewRule: "",
        createRule: "",
        updateRule: "",
        deleteRule: ""
    });

    // Create face_images collection
    const imagesCollection = new Collection({
        id: "face_images",
        name: "face_images",
        type: "base",
        system: false,
        schema: [
            {
                id: "user_id_field",
                name: "user_id",
                type: "relation",
                required: true,
                options: {
                    collectionId: "face_users",
                    cascadeDelete: true,
                    minSelect: null,
                    maxSelect: 1,
                    displayFields: ["username"]
                }
            },
            {
                id: "username_field",
                name: "username",
                type: "text",
                required: true,
                options: {
                    min: 1,
                    max: 100,
                    pattern: ""
                }
            },
            {
                id: "image_field",
                name: "image",
                type: "file",
                required: true,
                options: {
                    maxSelect: 1,
                    maxSize: 10485760, // 10MB
                    mimeTypes: [
                        "image/jpeg",
                        "image/png",
                        "image/gif",
                        "image/webp"
                    ],
                    thumbs: ["100x100", "200x200"]
                }
            },
            {
                id: "encoding_field",
                name: "encoding",
                type: "json",
                required: true,
                options: {}
            }
        ],
        indexes: [
            "CREATE INDEX idx_user_id ON face_images (user_id)",
            "CREATE INDEX idx_username ON face_images (username)"
        ],
        listRule: "",
        viewRule: "",
        createRule: "",
        updateRule: "",
        deleteRule: ""
    });

    return Dao(db).saveCollection(usersCollection)
        .then(() => Dao(db).saveCollection(imagesCollection));

}, (db) => {
    // Rollback: Delete collections
    const dao = new Dao(db);
    
    const imagesCollection = dao.findCollectionByNameOrId("face_images");
    if (imagesCollection) {
        dao.deleteCollection(imagesCollection);
    }
    
    const usersCollection = dao.findCollectionByNameOrId("face_users");
    if (usersCollection) {
        dao.deleteCollection(usersCollection);
    }
});
