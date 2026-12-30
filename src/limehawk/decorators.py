# --- Import --- #
import time
from functools import wraps

# --- Main --- #
def record(rec):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                rec.add({
                    "run_id": rec.run_id,
                    "name": func.__name__,
                    "args": [rec.describe(a) for a in args],
                    "kwargs": {k: rec.describe(v) for k, v in kwargs.items()},
                    "result": rec.describe(result),
                    "duration_ms": duration_ms,
                    "status": "ok"
                })
                return result

            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                rec.add({
                    "run_id": rec.run_id,
                    "name": func.__name__,
                    "args": [rec.describe(a) for a in args],
                    "kwargs": {k: rec.describe(v) for k, v in kwargs.items()},
                    "duration_ms": duration_ms,
                    "status": "error",
                    "error_type": type(e).__name__,
                    "error_msg": str(e)
                })
                raise

        return wrapper
    return decorator