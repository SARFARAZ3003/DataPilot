from crewai.memory.unified_memory import Memory
import os
storage_path = os.path.join(os.getcwd(), "test_lancedb_storage")
m = Memory(storage=storage_path)
print("Storage path configured natively:")
print(m.storage)
