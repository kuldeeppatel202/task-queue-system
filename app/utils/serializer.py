import json
import pickle
from typing import Any

class Serializer:
    """Handles serialization/deserialization of task data"""
    
    @staticmethod
    def serialize_json(data: Any) -> str:
        """Serialize data to JSON string"""
        return json.dumps(data)
    
    @staticmethod
    def deserialize_json(data: str) -> Any:
        """Deserialize JSON string to Python object"""
        return json.loads(data)
    
    @staticmethod
    def serialize_pickle(data: Any) -> bytes:
        """Serialize data using pickle"""
        return pickle.dumps(data)
    
    @staticmethod
    def deserialize_pickle(data: bytes) -> Any:
        """Deserialize pickle bytes to Python object"""
        return pickle.loads(data)
