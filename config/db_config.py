import os
import mysql.connector

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root123"),
    "database": os.getenv("MYSQL_DATABASE", "airline_reservation_system"),
    "auth_plugin": "mysql_native_password",
    "raise_on_warnings": True,
    "use_pure": True,
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)
