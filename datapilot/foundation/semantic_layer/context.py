"""Global Semantic Context State."""

from typing import Optional
from foundation.semantic_layer.models import DatasetProfile
from foundation.semantic_layer.synonym_engine import SynonymEngine
import threading

class SemanticContext:
    """Thread-safe global singleton maintaining the currently active dataset semantic mapping."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.profile = None
                cls._instance.synonym_engine = None
        return cls._instance

    def set_context(self, profile: DatasetProfile):
        """Bind a newly generated profile natively kicking off translation engines."""
        with self._lock:
            self.profile = profile
            self.synonym_engine = SynonymEngine(profile)

    def get_synonym_engine(self) -> Optional[SynonymEngine]:
        with self._lock:
            return self.synonym_engine
            
    def get_profile(self) -> Optional[DatasetProfile]:
        with self._lock:
            return self.profile

def get_semantic_context() -> SemanticContext:
    return SemanticContext()
