from functools import wraps


def check_result(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return f"Результат: {result}"

    return wrapper