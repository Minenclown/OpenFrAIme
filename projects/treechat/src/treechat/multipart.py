"""Multipart form-data builder for Treechat API."""

import uuid
from typing import Dict, Any


def build_multipart_formdata(fields: Dict[str, Any], boundary: str = None) -> tuple:
    """Build multipart/form-data body from fields dict.
    
    Args:
        fields: Dictionary of field names to values.
        boundary: Boundary string. If None, a UUID-based boundary is generated.
        
    Returns:
        Tuple of (body_bytes, content_type_string)
        
    Raises:
        ValueError: If JSON serialization of dict fields fails.
        KeyError: If required fields are missing.
    """
    import json  # Local import for better error handling
    
    if boundary is None:
        boundary = uuid.uuid4().hex
    
    body = bytearray()
    
    for name, value in fields.items():
        # Add boundary
        body.extend(f"--{boundary}\r\n".encode())
        
        if value is None:
            continue
            
        # Handle different value types
        if isinstance(value, dict):
            # JSON-encode dict values
            try:
                json_str = json.dumps(value)
            except (TypeError, ValueError) as e:
                raise ValueError(f"Failed to serialize field '{name}' as JSON: {e}")
            body.extend(f'Content-Disposition: form-data; name="{name}"\r\n'.encode())
            body.extend(f'Content-Type: application/json\r\n\r\n'.encode())
            body.extend(json_str.encode())
        elif isinstance(value, bytes):
            # Binary data
            body.extend(f'Content-Disposition: form-data; name="{name}"\r\n'.encode())
            body.extend(f'Content-Type: application/octet-stream\r\n\r\n'.encode())
            body.extend(value)
        else:
            # String value
            str_value = str(value)
            body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
            body.extend(str_value.encode())
        
        body.extend(b"\r\n")
    
    # Final boundary
    body.extend(f"--{boundary}--\r\n".encode())
    
    content_type = f"multipart/form-data; boundary={boundary}"
    return bytes(body), content_type
