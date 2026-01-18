from cryptography.fernet import Fernet
import base64
import hashlib

def generate_key(user_id: int) -> bytes:
    seed = f"cyberdudebivash_{user_id}".encode()
    return base64.urlsafe_b64encode(hashlib.sha256(seed).digest())

def encrypt_cred(value: str, user_id: int) -> str:
    key = generate_key(user_id)
    fernet = Fernet(key)
    return fernet.encrypt(value.encode()).decode()

def decrypt_cred(encrypted: str, user_id: int) -> str:
    key = generate_key(user_id)
    fernet = Fernet(key)
    return fernet.decrypt(encrypted.encode()).decode()

# © 2026 CyberDudeBivash Pvt. Ltd.