workspace {

    model {

        apiConsumer = person "API Consumer"

        system = softwareSystem "Software System" {

            apiApplication = container "API Application" {
                technology "Python 3.12, FastAPI 0.104"
                description "REST API providing CRUD operations for notes with automatic request validation and OpenAPI documentation generation"

                dataValidationLayer = component "Data Validation Layer" {
                    technology "Python 3.12, Pydantic 2.0"
                    description "Schema definitions for API requests and responses with automat ic validation"
                }
            }

            databaseLayer = container "Database Layer" {
                technology "Python 3.12, SQLAlchemy 2.0, SQLite 3"
                description "ORM-based persistence layer managing note storage and retrieva l"

                noteDataModel = component "Note Data Model" {
                    technology "SQLAlchemy ORM"
                }
            }

        }

        # Relationships
        apiApplication -> databaseLayer "Manages note persistence" "SQLAlchemy ORM"
        apiApplication -> dataModels "Validates request/response data" "Pydantic"
        apiConsumer -> apiApplication "Creates, reads, and deletes notes" "HTTPS/JSON"
        createNote -> databaseLayer "Persists new note"
        getNotes -> databaseLayer "Queries notes with pagination"
        getNote -> databaseLayer "Fetches note by ID"
        deleteNote -> databaseLayer "Removes note from database"
        databaseLayer -> sqliteDatabase "Reads and writes note data" "SQL/SQLite3"
        apiApplication -> databaseLayer "Requests database sessions" "SQLAl chemy ORM"
        apiApplication -> dataValidationLayer "Validates requests and formats respo nses"
        dataValidationLayer -> databaseLayer "Serializes ORM objects to API respon ses"

    }

    views {

        systemContext system "SystemContext" {
            include *
            autoLayout
        }

        container system "Containers" {
            include *
            autoLayout
        }

        component system "Components" {
            include *
            autoLayout
        }

        styles {
            element "Person" {
                shape person
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Component" {
                background #85bbf0
                color #000000
            }
        }
    }
}
