# AI-Control Hub Specification

This document outlines the technical specifications for the AI-Control Hub platform.

## Phase 2: Database and Authentication

This phase focused on establishing the core database schema and implementing user authentication and authorization.

### Database Schema

The primary database models are defined in `backend/src/models/database.py`. Key models include:

*   **Tenant**: Represents a customer or isolated environment.
    *   `id` (String UUID, PK)
    *   `name` (String)
    *   `slug` (String, Unique)
    *   ... (other fields as defined)
*   **User**: Represents a user within a tenant.
    *   `id` (String UUID, PK)
    *   `tenant_id` (String UUID, FK to Tenant)
    *   `email` (String, Unique)
    *   `username` (String)
    *   `password_hash` (String)
    *   `role` (String, e.g., 'admin', 'user')
    *   ... (other fields as defined)
*   **RuntimeEngine**: Defines available AI runtime engines.
*   **Workflow**: Represents AI workflows configured by users.
*   **WorkflowExecution**: Logs executions of workflows.
*   **DataSource**: For data ingestion.
*   **AuditLog**: For tracking actions.

(Refer to `backend/src/models/database.py` for the complete schema and relationships.)

### Authentication Flow

1.  **Registration (`/api/auth/register`)**:
    *   New users provide email, password, username, and `tenant_id`.
    *   The password is hashed using Werkzeug security utilities.
    *   A new User record is created.
2.  **Login (`/api/auth/login`)**:
    *   Users submit email and password.
    *   The system verifies credentials against the stored hashed password.
    *   Upon success, a JSON Web Token (JWT) is issued.
3.  **Authenticated Requests**:
    *   The JWT must be included in the `Authorization` header (Bearer token) for protected API endpoints.
    *   Flask-JWT-Extended is used to manage token verification.
4.  **Role-Based Access Control (RBAC)**:
    *   Custom decorators (e.g., `@admin_required` in `backend/src/decorators.py`) are used to restrict access to certain endpoints based on user roles stored in the User model.

### Database Migrations
Flask-Migrate is used for managing database schema changes. Migration scripts are located in the `backend/migrations` directory.
