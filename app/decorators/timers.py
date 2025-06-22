import inspect
from functools import wraps
from logging import getLogger
from time import perf_counter
from timeit import default_timer as timer
from typing import Callable

from app.core.settings import settings


def console_timer(func: Callable) -> Callable:
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start: float = timer()
        result = await func(*args, **kwargs)
        end: float = timer()
        print(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start: float = timer()
        result = func(*args, **kwargs)
        end: float = timer()
        print(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper


def performance_timer(func: Callable) -> Callable:
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start: float = perf_counter()
        result = await func(*args, **kwargs)
        end: float = perf_counter()
        print(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start: float = perf_counter()
        result = func(*args, **kwargs)
        end: float = perf_counter()
        print(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper


def local_log_timer(func: Callable) -> Callable:
    logger = getLogger()

    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start: float = timer()
        result = await func(*args, **kwargs)
        end: float = timer()
        logger.info(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start: float = timer()
        result = func(*args, **kwargs)
        end: float = timer()
        logger.info(f"Function {func.__name__} executed in {end - start:.6f} seconds")
        return result

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper


def logging_timer(func: Callable) -> Callable:
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start: float = timer()
        result = await func(*args, **kwargs)
        end: float = timer()
        settings.LOGGER.info(
            f"Function {func.__name__} executed in {end - start:.6f} seconds"
        )
        return result

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start: float = timer()
        result = func(*args, **kwargs)
        end: float = timer()
        settings.LOGGER.info(
            f"Function {func.__name__} executed in {end - start:.6f} seconds"
        )
        return result

    return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper
