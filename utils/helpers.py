import hashlib
import hmac
import secrets
import uuid
from datetime import datetime


passwordHashIterations = 600_000


def uniqueId():
    return uuid.uuid4().hex[:8]


def uniqueID():
    return uniqueId()


def createdAt():
    return datetime.now().isoformat()


def createAt():
    return createdAt()


def hashPassword(password):
    salt = secrets.token_bytes(16)
    passwordHash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        passwordHashIterations,
    )
    return passwordHash.hex(), salt.hex()


def verifyPassword(password, passwordHash, salt):
    candidate = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        passwordHashIterations,
    ).hex()
    return hmac.compare_digest(candidate, passwordHash)