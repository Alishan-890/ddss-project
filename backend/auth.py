"""
Authentication, Authorization, and Roll Number Validation Module for DDSS.
Uses hashlib.pbkdf2_hmac with salt for password security.
"""

import os
import re
import csv
import secrets
import hashlib
import hmac
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, Set
from fastapi import HTTPException, Security, status, Header

ROLL_PATTERN = re.compile(r"^\d{2}F-DS-\d{2,3}$")
PAK_PHONE_PATTERN = re.compile(r"^(\+923\d{9}|03\d{9})$")
NAME_PATTERN = re.compile(r"^[A-Za-z\s]{3,60}$")

# In-memory active sessions: token -> session dict
# {
#   "username": str,
#   "role": "admin" | "cabinet",
#   "full_name": str,
#   "title": str
# }
ACTIVE_SESSIONS: Dict[str, Dict[str, Any]] = {}

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROLL_FILE = PROJECT_ROOT / "allowed_roll_numbers.csv"


def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """
    Hashes password using PBKDF2 HMAC SHA-256 with 100,000 iterations.
    Returns (hex_hash, salt).
    """
    if not salt:
        salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100_000
    ).hex()
    return hashed, salt


def verify_password(password: str, salt: str, expected_hash: str) -> bool:
    """Verifies that password matches expected hash for given salt."""
    computed_hash, _ = hash_password(password, salt)
    return hmac.compare_digest(computed_hash, expected_hash)


def create_session(username: str, role: str, full_name: str, title: str = "") -> str:
    """Generates a secure token and registers a session."""
    token = secrets.token_hex(32)
    ACTIVE_SESSIONS[token] = {
        "username": username,
        "role": role,
        "full_name": full_name,
        "title": title
    }
    return token


def invalidate_session(token: str) -> bool:
    """Logs out by removing the token."""
    if token in ACTIVE_SESSIONS:
        del ACTIVE_SESSIONS[token]
        return True
    return False


def get_session(token: Optional[str]) -> Optional[Dict[str, Any]]:
    """Retrieves session dict for a token if valid."""
    if not token:
        return None
    return ACTIVE_SESSIONS.get(token)


def get_current_user_from_header(
    authorization: Optional[str] = Header(None),
    x_auth_token: Optional[str] = Header(None)
) -> Dict[str, Any]:
    """
    Dependency extracting current user from Authorization or X-Auth-Token header.
    """
    token = None
    if x_auth_token:
        token = x_auth_token
    elif authorization:
        parts = authorization.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            token = parts[1]
        else:
            token = authorization

    session = get_session(token)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authentication credentials"
        )
    return session


def require_role(allowed_roles: list[str]):
    """Decorator / dependency factory enforcing user roles."""
    def _role_checker(
        authorization: Optional[str] = Header(None),
        x_auth_token: Optional[str] = Header(None)
    ) -> Dict[str, Any]:
        user = get_current_user_from_header(authorization, x_auth_token)
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Forbidden: action requires one of {allowed_roles}"
            )
        return user
    return _role_checker


# ============================================================================
# Roll Number and Input Validation
# ============================================================================

def valid_roll_no(roll: str) -> bool:
    """Validates the standard DUET Data Science roll number format."""
    if not roll:
        return False
    return ROLL_PATTERN.fullmatch(roll.strip().upper()) is not None


def get_allowed_roll_numbers() -> Set[str]:
    """Reads allowed roll numbers from allowed_roll_numbers.csv."""
    allowed = set()
    if not os.path.exists(ALLOWED_ROLL_FILE):
        return allowed

    with open(ALLOWED_ROLL_FILE, mode="r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            item = row[0].strip().upper()
            if item and item != "ROLL_NO" and valid_roll_no(item):
                allowed.add(item)
    return allowed


def save_allowed_roll_numbers(roll_list: list[str]) -> None:
    """Overwrites or updates allowed_roll_numbers.csv."""
    cleaned = sorted({r.strip().upper() for r in roll_list if valid_roll_no(r.strip().upper())})
    with open(ALLOWED_ROLL_FILE, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["roll_no"])
        for r in cleaned:
            writer.writerow([r])


def is_roll_number_allowed(roll: str) -> Tuple[bool, str]:
    """
    Checks if roll number is well-formatted and present in allowed list.
    Returns (is_allowed, error_message).
    """
    clean_roll = roll.strip().upper()
    if not valid_roll_no(clean_roll):
        return False, f"Invalid roll number format: '{roll}'. Expected format like 25F-DS-052 (Data Science only)."

    allowed_set = get_allowed_roll_numbers()
    if clean_roll not in allowed_set:
        return False, f"Roll number '{clean_roll}' is not in the allowed university Data Science student list."

    return True, ""


def validate_candidate_name(name: str) -> Tuple[bool, str]:
    """Validates candidate name: letters and spaces only, 3 to 60 characters."""
    clean_name = name.strip()
    if not NAME_PATTERN.fullmatch(clean_name):
        return False, "Candidate name must contain only letters and spaces, between 3 and 60 characters."
    return True, ""


def validate_phone_number(phone: str) -> Tuple[bool, str]:
    """Validates Pakistani phone number."""
    clean_phone = phone.strip().replace(" ", "").replace("-", "")
    if not PAK_PHONE_PATTERN.fullmatch(clean_phone):
        return False, "Invalid Pakistani phone number. Must be like 03001234567 or +923001234567."
    return True, ""
