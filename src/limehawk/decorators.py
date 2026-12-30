# --- Import --- #
import time, atexit
from functools import wraps
from src.limehawk.recorder import Recorder

# --- Preamble --- #
rec = Recorder("runtime_trace.jsonl")
atexit.register(rec.flush)

# --- Main --- #
def _wrap(target_rec, func): # Private function
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            duration_ms = (time.perf_counter() - start) * 1000
            target_rec.add({
                "run_id": target_rec.run_id,
                "name": func.__name__,
                "args": [target_rec.describe(a) for a in args],
                "kwargs": {k: target_rec.describe(v) for k, v in kwargs.items()},
                "result": target_rec.describe(result),
                "duration_ms": duration_ms,
                "status": "ok"
            })
            return result

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            target_rec.add({
                "run_id": target_rec.run_id,
                "name": func.__name__,
                "args": [target_rec.describe(a) for a in args],
                "kwargs": {k: target_rec.describe(v) for k, v in kwargs.items()},
                "duration_ms": duration_ms,
                "status": "error",
                "error_type": type(e).__name__,
                "error_msg": str(e)
            })
            raise
    return wrapper

def record(obj):
    """
    Takes either a function or a recorder. Use case can be @record for default recorder
    or @record(custom) for custom recorder.

    :param obj:
    :return:
    """
    if isinstance(obj, Recorder):
        return lambda func: _wrap(obj, func)
    return _wrap(rec, obj)