# --- Import --- #
import json, uuid, hashlib
import numpy as np
from pathlib import Path

# --- Main --- #
class Recorder:
    def __init__(self, path="trace.jsonl"):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.buffer = []
        self.run_id = uuid.uuid4().hex # Lazy run

    def __enter__(self):
        self.run_id = uuid.uuid4().hex # Creates new ID when used in with statement
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.flush()
        return False # Allows exceptions to pass through, no handling, never hide crash

    @staticmethod
    def describe(value):
        if isinstance(value, np.ndarray):
            return {
                'type' : 'ndarray',
                'shape' : list(value.shape),
                'dtype': str(value.dtype),
                'sha1': hashlib.sha1(value.tobytes()).hexdigest()[:12], # Up to 12 digits
            }
        try:
            json.dumps(value)
            return {'type': 'value', 'value': value}
        except (TypeError, ValueError):
            return {'type': type(value).__name__}

    def add(self, record):
        self.buffer.append(record)

        if len(self.buffer) >= 100:
            self.flush()

    def flush(self):
        with open(self.path, mode = 'a') as f: # "a" append mode
            for record in self.buffer:
                f.write(json.dumps(record) + "\n")

        self.buffer.clear()