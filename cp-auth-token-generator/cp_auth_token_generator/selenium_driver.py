from __future__ import annotations
from typing import Any, Callable, Optional
from urllib.parse import parse_qs

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions
from webdriver_manager.chrome import ChromeDriverManager

from cp_auth_token_generator.base_driver import BaseDriver


class SeleniumDriver(BaseDriver):
    def __init__(self, headless: bool = True, wait_time: int = 10) -> None:
        super().__init__(headless, wait_time)
        chrome_options = Options()

        if headless:
            chrome_options.add_argument("--headless=new")

        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-infobars")

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=chrome_options
        )
        self.wait = WebDriverWait(self.driver, wait_time)

    def __enter__(self) -> SeleniumDriver:
        return self

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> None:
        self.driver.quit()

    def open(self, url: str) -> None:
        self.driver.get(url)

    def disable_animations(self) -> None:
        self.driver.execute_script(
            """
            const style = document.createElement('style');
            style.innerHTML = '* { transition: none !important; animation: none !important; }';
            document.head.appendChild(style);
            """
        )

    def wait_for_element(self, by: str, selector: str) -> Any:
        return self.wait.until(
            expected_conditions.presence_of_element_located((by, selector))
        )

    def click_when_ready(self, by: str, selector: str) -> None:
        self.wait_for_element(by, selector).click()

    def send_keys_when_ready(self, by: str, selector: str, keys: str) -> None:
        self.wait_for_element(by, selector).send_keys(keys)

    def wait_for_condition(self, condition: Callable[[Any], bool]) -> None:
        self.wait.until(condition)

    @property
    def location_hash_tokens(self) -> dict[str, list[str]]:
        fragment = self.driver.execute_script("return window.location.hash")
        if fragment.startswith("#"):
            fragment = fragment[1:]
        return parse_qs(fragment)

    @property
    def cookies(self) -> list[dict[str, str]]:
        return self.driver.get_cookies()
