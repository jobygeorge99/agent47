"""
Security utilities for authentication and encryption
"""

import hashlib
import base64
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from jose import JWTError, jwt
from passlib.context import CryptContext
import structlog

from app.core.config import settings

logger = structlog.get_logger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Encryption key derivation
def derive_key(password: str, salt: bytes) -> bytes:
    """Derive encryption key from password and salt"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return kdf.derive(password.encode())

class SecurityManager:
    """Security manager for encryption and authentication"""
    
    def __init__(self):
        self.encryption_key = settings.ENCRYPTION_KEY.encode()
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
    
    def hash_password(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create JWT refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError as e:
            logger.error(f"Token verification failed: {e}")
            return None
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt data using AES-GCM"""
        try:
            # Generate a random nonce
            nonce = os.urandom(12)
            
            # Create cipher
            cipher = AESGCM(self.encryption_key)
            
            # Encrypt data
            ciphertext = cipher.encrypt(nonce, data.encode(), None)
            
            # Combine nonce and ciphertext
            encrypted_data = nonce + ciphertext
            
            # Encode as base64
            return base64.b64encode(encrypted_data).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt data using AES-GCM"""
        try:
            # Decode from base64
            data = base64.b64decode(encrypted_data.encode())
            
            # Extract nonce and ciphertext
            nonce = data[:12]
            ciphertext = data[12:]
            
            # Create cipher
            cipher = AESGCM(self.encryption_key)
            
            # Decrypt data
            plaintext = cipher.decrypt(nonce, ciphertext, None)
            
            return plaintext.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def generate_salt(self) -> str:
        """Generate a random salt"""
        return base64.b64encode(os.urandom(16)).decode()
    
    def hash_with_salt(self, data: str, salt: str) -> str:
        """Hash data with salt"""
        salt_bytes = base64.b64decode(salt.encode())
        key = derive_key(data, salt_bytes)
        return base64.b64encode(key).decode()

# Global security manager instance
security_manager = SecurityManager()

def init_security():
    """Initialize security components"""
    logger.info("Security components initialized")

# Import os for random generation
import os 