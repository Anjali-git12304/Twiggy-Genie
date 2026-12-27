import json
import os
import hashlib
import secrets
import auth

USERS_FILE = "users.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return {}

    with open(USERS_FILE, "r") as file:
        return json.load(file)


def save_users(users):
    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    )

    return salt, hashed.hex()


def signup(name, email, password):
    users = load_users()
    email = email.strip().lower()

    if not name.strip() or not email or not password:
        return False, "Please fill all fields."

    if email in users:
        return False, "Email already registered."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt, password_hash = hash_password(password)

    users[email] = {
        "name": name.strip(),
        "salt": salt,
        "password_hash": password_hash
    }

    save_users(users)
    return True, "Signup successful!"


def login(email, password):
    users = load_users()
    email = email.strip().lower()

    user = users.get(email)

    if not user:
        return False, None

    salt, password_hash = hash_password(
        password,
        user["salt"]
    )

    if secrets.compare_digest(
        password_hash,
        user["password_hash"]
    ):
        return True, user["name"]

    return False, None