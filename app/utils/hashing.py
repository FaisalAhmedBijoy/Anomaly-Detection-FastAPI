import hashlib
import json
from typing import Any, Optional


def hash_sha256(data: str) -> str:
    """Generate SHA256 hash of a string."""
    return hashlib.sha256(data.encode()).hexdigest()


def hash_object(obj: Any) -> str:
    """Generate SHA256 hash of an object (converted to JSON)."""
    json_str = json.dumps(obj, sort_keys=True, default=str)
    return hash_sha256(json_str)


def chain_hash(previous_hash: Optional[str], current_data: Any) -> str:
    """Create a hash chain by combining previous hash with current data."""
    current_hash = hash_object(current_data)
    
    if previous_hash:
        combined = f"{previous_hash}{current_hash}"
        return hash_sha256(combined)
    
    return current_hash


def verify_hash_chain(records: list) -> bool:
    """Verify integrity of a hash chain."""
    if not records:
        return True
    
    previous_hash = None
    for record in records:
        expected_hash = chain_hash(previous_hash, record)
        if record.get("current_hash") != expected_hash:
            return False
        previous_hash = record.get("current_hash")
    
    return True
