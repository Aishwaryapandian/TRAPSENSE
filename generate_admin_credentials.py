
from pathlib import Path
import getpass
import hashlib
import secrets
import base64

env_file = Path(".env")

password = getpass.getpass("Create your TRAPSENSE admin password: ")
confirm = getpass.getpass("Confirm your password: ")

if password != confirm:
    raise SystemExit("Passwords do not match.")

if len(password) < 12:
    raise SystemExit("Password must contain at least 12 characters.")

iterations = 310000
salt = secrets.token_bytes(16)
digest = hashlib.pbkdf2_hmac(
    "sha256", password.encode("utf-8"), salt, iterations
)

encode = lambda value: base64.urlsafe_b64encode(value).decode().rstrip("=")

password_hash = (
    f"pbkdf2_sha256${iterations}${encode(salt)}${encode(digest)}"
)
session_secret = secrets.token_urlsafe(48)

existing = env_file.read_text(encoding="utf-8") if env_file.exists() else ""
keys = {"ADMIN_USERNAME", "ADMIN_PASSWORD_HASH", "SESSION_SECRET"}

lines = [
    line for line in existing.splitlines()
    if not any(line.startswith(key + "=") for key in keys)
]

lines.extend([
    "ADMIN_USERNAME=aishh",
    f"ADMIN_PASSWORD_HASH={password_hash}",
    f"SESSION_SECRET={session_secret}",
])

env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("\nTRAPSENSE admin credentials created successfully.")
print("Username: aishh")
print("Password hash and session secret saved in local .env")
print("Do not upload .env to GitHub.")
