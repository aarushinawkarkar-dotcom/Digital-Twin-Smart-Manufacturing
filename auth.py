import sqlite3
import hashlib
import os
import hmac
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "digital_twin.db")


def hash_password(password):
    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    )
    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_password):
    try:
        salt_hex, hash_hex = stored_password.split(":")
        salt = bytes.fromhex(salt_hex)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            200000
        )

        return hmac.compare_digest(
    password_hash.hex(),
    hash_hex
)
    except ValueError:
        return False


def register_company(company_name, email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        hashed_password = hash_password(password)

        cursor.execute("""
            INSERT INTO companies (company_name, email, password)
            VALUES (?, ?, ?)
        """, (company_name, email.lower().strip(), hashed_password))

        conn.commit()
        return True, "Company registered successfully!"

    except sqlite3.IntegrityError:
        return False, "This email is already registered."

    finally:
        conn.close()


def login_company(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT company_id, company_name, password FROM companies WHERE email = ?",
        (email.lower().strip(),)
    )

    company = cursor.fetchone()
    conn.close()

    if company and verify_password(password, company[2]):
        return True, {
            "company_id": company[0],
            "company_name": company[1]
        }

    return False, "Invalid email or password."