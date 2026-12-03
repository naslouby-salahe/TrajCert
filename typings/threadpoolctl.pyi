from types import TracebackType
from typing import Self, TypedDict

class ThreadPoolInfo(TypedDict):
    prefix: str
    filepath: str
    num_threads: int | None
    version: str | None

def threadpool_info() -> list[ThreadPoolInfo]: ...

class threadpool_limits:
    def __init__(self, limits: int) -> None: ...
    def __enter__(self) -> Self: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...
