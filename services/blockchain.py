"""
Blockchain service for digital ID management
Simulates blockchain functionality for tourist digital IDs
"""

import hashlib
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Tuple
import os
from dotenv import load_dotenv

load_dotenv()

# Simulated blockchain storage (in production, use actual blockchain)
BLOCKCHAIN_STORAGE = {}

def generate_digital_id(tourist_data: Dict) -> Tuple[str, str]:
    """
    Generate a blockchain-based digital ID for tourist
    
    Args:
        tourist_data: Dictionary containing tourist information
        
    Returns:
        Tuple of (digital_id_hash, blockchain_address)
    """
    try:
        # Create unique blockchain address
        blockchain_address = f"0x{hashlib.sha256(str(uuid.uuid4()).encode()).hexdigest()[:40]}"
        
        # Create digital ID payload
        digital_id_payload = {
            "blockchain_address": blockchain_address,
            "tourist_data": tourist_data,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(days=365)).isoformat(),
            "version": "1.0",
            "issuer": "Smart Tourist Safety System"
        }
        
        # Generate hash of the digital ID
        digital_id_string = json.dumps(digital_id_payload, sort_keys=True)
        digital_id_hash = hashlib.sha256(digital_id_string.encode()).hexdigest()
        
        # Store in simulated blockchain
        BLOCKCHAIN_STORAGE[blockchain_address] = {
            "digital_id_hash": digital_id_hash,
            "payload": digital_id_payload,
            "block_number": len(BLOCKCHAIN_STORAGE) + 1,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return digital_id_hash, blockchain_address
        
    except Exception as e:
        raise Exception(f"Failed to generate digital ID: {str(e)}")

def verify_digital_id(digital_id_hash: str, blockchain_address: str) -> bool:
    """
    Verify a digital ID against the blockchain
    
    Args:
        digital_id_hash: The hash of the digital ID
        blockchain_address: The blockchain address
        
    Returns:
        Boolean indicating if the digital ID is valid
    """
    try:
        # Check if blockchain address exists
        if blockchain_address not in BLOCKCHAIN_STORAGE:
            return False
        
        # Get stored data
        stored_data = BLOCKCHAIN_STORAGE[blockchain_address]
        
        # Verify hash matches
        if stored_data["digital_id_hash"] != digital_id_hash:
            return False
        
        # Check if not expired
        expires_at = datetime.fromisoformat(stored_data["payload"]["expires_at"])
        if datetime.utcnow() > expires_at:
            return False
        
        return True
        
    except Exception as e:
        print(f"Digital ID verification error: {str(e)}")
        return False

def get_digital_id_data(blockchain_address: str) -> Dict:
    """
    Get digital ID data from blockchain
    
    Args:
        blockchain_address: The blockchain address
        
    Returns:
        Dictionary containing digital ID data
    """
    try:
        if blockchain_address not in BLOCKCHAIN_STORAGE:
            return None
        
        return BLOCKCHAIN_STORAGE[blockchain_address]["payload"]
        
    except Exception as e:
        print(f"Failed to get digital ID data: {str(e)}")
        return None

def revoke_digital_id(blockchain_address: str, reason: str = "Revoked by authority") -> bool:
    """
    Revoke a digital ID
    
    Args:
        blockchain_address: The blockchain address
        reason: Reason for revocation
        
    Returns:
        Boolean indicating success
    """
    try:
        if blockchain_address not in BLOCKCHAIN_STORAGE:
            return False
        
        # Mark as revoked
        BLOCKCHAIN_STORAGE[blockchain_address]["revoked"] = True
        BLOCKCHAIN_STORAGE[blockchain_address]["revocation_reason"] = reason
        BLOCKCHAIN_STORAGE[blockchain_address]["revoked_at"] = datetime.utcnow().isoformat()
        
        return True
        
    except Exception as e:
        print(f"Failed to revoke digital ID: {str(e)}")
        return False

def is_digital_id_revoked(blockchain_address: str) -> bool:
    """
    Check if a digital ID is revoked
    
    Args:
        blockchain_address: The blockchain address
        
    Returns:
        Boolean indicating if revoked
    """
    try:
        if blockchain_address not in BLOCKCHAIN_STORAGE:
            return True  # Consider non-existent as revoked
        
        return BLOCKCHAIN_STORAGE[blockchain_address].get("revoked", False)
        
    except Exception as e:
        print(f"Failed to check revocation status: {str(e)}")
        return True

def get_blockchain_stats() -> Dict:
    """
    Get blockchain statistics
    
    Returns:
        Dictionary containing blockchain stats
    """
    try:
        total_ids = len(BLOCKCHAIN_STORAGE)
        revoked_ids = sum(1 for data in BLOCKCHAIN_STORAGE.values() if data.get("revoked", False))
        active_ids = total_ids - revoked_ids
        
        return {
            "total_digital_ids": total_ids,
            "active_digital_ids": active_ids,
            "revoked_digital_ids": revoked_ids,
            "blockchain_addresses": list(BLOCKCHAIN_STORAGE.keys())
        }
        
    except Exception as e:
        print(f"Failed to get blockchain stats: {str(e)}")
        return {}

def validate_tourist_data(tourist_data: Dict) -> bool:
    """
    Validate tourist data before creating digital ID
    
    Args:
        tourist_data: Dictionary containing tourist information
        
    Returns:
        Boolean indicating if data is valid
    """
    try:
        required_fields = ["user_id", "email", "full_name", "nationality"]
        
        for field in required_fields:
            if field not in tourist_data or not tourist_data[field]:
                return False
        
        # Validate email format
        email = tourist_data["email"]
        if "@" not in email or "." not in email:
            return False
        
        # Validate user_id format (should be UUID)
        try:
            uuid.UUID(tourist_data["user_id"])
        except ValueError:
            return False
        
        return True
        
    except Exception as e:
        print(f"Tourist data validation error: {str(e)}")
        return False

def create_digital_id_qr_data(digital_id_hash: str, blockchain_address: str) -> str:
    """
    Create QR code data for digital ID
    
    Args:
        digital_id_hash: The hash of the digital ID
        blockchain_address: The blockchain address
        
    Returns:
        JSON string for QR code
    """
    try:
        qr_data = {
            "type": "tourist_digital_id",
            "digital_id_hash": digital_id_hash,
            "blockchain_address": blockchain_address,
            "verification_url": f"https://api.touristsafety.com/verify/{digital_id_hash}",
            "generated_at": datetime.utcnow().isoformat()
        }
        
        return json.dumps(qr_data)
        
    except Exception as e:
        print(f"Failed to create QR data: {str(e)}")
        return ""

def get_digital_id_transaction_history(blockchain_address: str) -> list:
    """
    Get transaction history for a digital ID
    
    Args:
        blockchain_address: The blockchain address
        
    Returns:
        List of transactions
    """
    try:
        if blockchain_address not in BLOCKCHAIN_STORAGE:
            return []
        
        # Simulate transaction history
        transactions = [
            {
                "transaction_id": f"tx_{hashlib.sha256(blockchain_address.encode()).hexdigest()[:16]}",
                "type": "create",
                "timestamp": BLOCKCHAIN_STORAGE[blockchain_address]["timestamp"],
                "block_number": BLOCKCHAIN_STORAGE[blockchain_address]["block_number"],
                "status": "confirmed"
            }
        ]
        
        # Add revocation transaction if revoked
        if BLOCKCHAIN_STORAGE[blockchain_address].get("revoked", False):
            transactions.append({
                "transaction_id": f"tx_{hashlib.sha256(f'{blockchain_address}_revoke'.encode()).hexdigest()[:16]}",
                "type": "revoke",
                "timestamp": BLOCKCHAIN_STORAGE[blockchain_address]["revoked_at"],
                "block_number": BLOCKCHAIN_STORAGE[blockchain_address]["block_number"] + 1,
                "status": "confirmed",
                "reason": BLOCKCHAIN_STORAGE[blockchain_address]["revocation_reason"]
            })
        
        return transactions
        
    except Exception as e:
        print(f"Failed to get transaction history: {str(e)}")
        return []
