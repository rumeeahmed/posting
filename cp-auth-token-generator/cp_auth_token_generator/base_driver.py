from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Callable, Optional


class BaseDriver(ABC):
    """Abstract browser automation interface."""

    def __init__(self, headless: bool = True, wait_time: int = 10) -> None: ...

    @abstractmethod
    def __enter__(self) -> BaseDriver: ...

    @abstractmethod
    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> None: ...

    @abstractmethod
    def open(self, url: str) -> None: ...

    @abstractmethod
    def disable_animations(self) -> None: ...

    @abstractmethod
    def wait_for_element(self, by: str, selector: str) -> Any: ...

    @abstractmethod
    def click_when_ready(self, by: str, selector: str) -> None: ...

    @abstractmethod
    def send_keys_when_ready(self, by: str, selector: str, keys: str) -> None: ...

    @abstractmethod
    def wait_for_condition(self, condition: Callable[[Any], bool]) -> None: ...

    @property
    @abstractmethod
    def location_hash_tokens(self) -> dict[str, list[str]]: ...

    @property
    @abstractmethod
    def cookies(self) -> list[dict[str, str]]: ...
