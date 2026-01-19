from __future__ import annotations

import sys
import time
import subprocess
from typing import Any, Callable, Optional
from urllib.parse import parse_qs


from playwright.sync_api import (
    sync_playwright,
    Playwright,
    Browser,
    Page,
    ElementHandle,
)

from cp_auth_token_generator.base_driver import BaseDriver


class _PageWrapper:
    """Adapter to mimic Selenium's execute_script for Playwright Page."""

    def __init__(self, page: Page) -> None:
        self._page = page

    def execute_script(self, script: str) -> Any:
        script = script.strip()
        if script.startswith("return "):
            script = script[len("return ") :]
        return self._page.evaluate(f"() => {script}")


class PlaywrightDriver(BaseDriver):
    def __init__(self, headless: bool = True, wait_time: int = 10) -> None:
        super().__init__(headless, wait_time)
        self.headless = headless
        self.wait_time = wait_time
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None

    def __enter__(self) -> PlaywrightDriver:
        try:
            self._playwright = sync_playwright().start()
        except Exception:

            subprocess.run(
                [sys.executable, "-m", "playwright", "install", "chromium"], check=True
            )
            self._playwright = sync_playwright().start()

        self._browser = self._playwright.chromium.launch(headless=self.headless)
        self._page = self._browser.new_page()
        self._page.set_default_timeout(self.wait_time * 1000)
        return self

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> None:
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()

    def open(self, url: str) -> None:
        assert self._page
        self._page.goto(url)

    def disable_animations(self) -> None:
        assert self._page
        self._page.add_style_tag(
            content="* { transition: none !important; animation: none !important; }"
        )

    def wait_for_element(self, by: str, selector: str) -> ElementHandle:
        assert self._page
        if by.lower() == "css selector":
            element = self._page.wait_for_selector(selector)
            assert element
            return element
        raise ValueError(f"Unsupported locator type: {by}")

    def click_when_ready(self, by: str, selector: str) -> None:
        self.wait_for_element(by, selector).click()

    def send_keys_when_ready(self, by: str, selector: str, keys: str) -> None:
        self.wait_for_element(by, selector).fill(keys)

    def wait_for_condition(self, condition: Callable[[Any], bool]) -> None:
        assert self._page
        wrapper = _PageWrapper(self._page)
        start = time.time()
        while time.time() - start < self.wait_time:
            if condition(wrapper):
                return
            time.sleep(0.1)
        raise TimeoutError("Condition not met within timeout")

    @property
    def location_hash_tokens(self) -> dict[str, list[str]]:
        assert self._page
        fragment: str = self._page.evaluate("() => window.location.hash")
        if fragment.startswith("#"):
            fragment = fragment[1:]
        return parse_qs(fragment)

    @property
    def cookies(self) -> list[dict[str, str]]:
        assert self._page
        return [
            {
                "name": str(c["name"]),
                "value": str(c["value"]),
                "domain": str(c["domain"]),
            }
            for c in self._page.context.cookies()
        ]
