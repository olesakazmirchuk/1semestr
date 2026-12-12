from functools import wraps


def to_int(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if isinstance(result, (int, float)):
            return int(result)
        return result

    return wrapper