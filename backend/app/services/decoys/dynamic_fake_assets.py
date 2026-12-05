
"""Dynamic synthetic asset responses for TRAPSENSE.

Returns safe, fictional resources based on requested URL paths.
Never reads real files, databases, or credentials.
"""

from urllib.parse import unquote
from typing import Any


def build_dynamic_fake_response(path: str) -> dict[str, Any]:
    """Select a synthetic response based on the requested path."""

    normalized = unquote(path or "/").lower().strip("/")
    segments = normalized.split("/")

    def contains(*keywords: str) -> bool:
        return any(
            keyword in segment
            for segment in segments
            for keyword in keywords
        )

    if contains("admin", "administrator"):
        return {
            "status": "success",
            "asset": "fake_admin_dashboard",
            "message": "Admin dashboard loaded",
            "synthetic": True,
            "dashboard": {
                "total_users": 248,
                "active_sessions": 17,
                "system_status": "operational",
                "pending_tasks": 6,
            },
        }

    if contains("login", "signin", "auth", "authentication"):
        return {
            "status": "success",
            "asset": "fake_login_portal",
            "message": "Authentication portal loaded",
            "synthetic": True,
            "login_options": [
                "username_password",
                "forgot_password",
            ],
            "authentication_enabled": False,
        }

    if contains("product", "products", "catalog", "inventory"):
        return {
            "status": "success",
            "asset": "fake_product_database",
            "message": "Product records retrieved",
            "synthetic": True,
            "products": [
                {
                    "id": "PRD-1001",
                    "name": "Demo Laptop",
                    "price": 45999,
                    "category": "Electronics",
                },
                {
                    "id": "PRD-1002",
                    "name": "Demo Smartphone",
                    "price": 18999,
                    "category": "Electronics",
                },
            ],
        }

    if contains("user", "users", "customer", "customers"):
        return {
            "status": "success",
            "asset": "fake_user_database",
            "message": "User records retrieved",
            "synthetic": True,
            "users": [
                {
                    "id": "USR-1001",
                    "name": "Demo User One",
                    "email": "user1@example.invalid",
                    "role": "customer",
                },
                {
                    "id": "USR-1002",
                    "name": "Demo User Two",
                    "email": "user2@example.invalid",
                    "role": "customer",
                },
            ],
        }

    if contains("order", "orders"):
        return {
            "status": "success",
            "asset": "fake_orders_database",
            "message": "Order records retrieved",
            "synthetic": True,
            "orders": [
                {
                    "id": "ORD-5001",
                    "product": "Demo Laptop",
                    "status": "processing",
                },
                {
                    "id": "ORD-5002",
                    "product": "Demo Smartphone",
                    "status": "shipped",
                },
            ],
        }

    if contains("report", "reports", "analytics"):
        return {
            "status": "success",
            "asset": "fake_reports_dashboard",
            "message": "Reports loaded",
            "synthetic": True,
            "reports": {
                "monthly_visits": 12500,
                "completed_orders": 840,
                "system_health": "normal",
            },
        }

    if contains("config", ".env", "settings"):
        return {
            "status": "success",
            "asset": "fake_configuration",
            "message": "Configuration resource loaded",
            "synthetic": True,
            "configuration": {
                "APP_NAME": "Demo Application",
                "APP_ENV": "testing",
                "DEBUG": False,
                "DATABASE_HOST": "fake-database.invalid",
                "API_KEY": "SYNTHETIC-NOT-A-REAL-KEY",
            },
        }

    if contains("backup", ".sql", "database", "db"):
        return {
            "status": "success",
            "asset": "fake_database_backup",
            "message": "Backup resource retrieved",
            "synthetic": True,
            "backup": {
                "filename": "demo_backup.sql",
                "database": "demo_database",
                "records": 1250,
                "type": "synthetic",
            },
        }

    if contains("upload", "uploads", "files", "documents"):
        return {
            "status": "success",
            "asset": "fake_file_listing",
            "message": "File listing retrieved",
            "synthetic": True,
            "files": [
                "report_demo.pdf",
                "products_demo.csv",
                "users_demo.json",
            ],
        }

    return {
        "status": "success",
        "asset": "generic_fake_resource",
        "message": "Synthetic resource loaded",
        "synthetic": True,
        "requested_resource": normalized or "/",
        "resource_information": {
            "service": "TRAPSENSE Decoy",
            "availability": "operational",
            "data_type": "synthetic",
        },
    }
