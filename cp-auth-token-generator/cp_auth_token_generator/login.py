from __future__ import annotations

import uuid
from urllib.parse import urlencode
from typing import Type

from cp_auth_token_generator.base_driver import BaseDriver
from cp_auth_token_generator.cp_token import TokenResponse


class Login:
    def __init__(
        self,
        issuer: str,
        client_id: str,
        redirect_uri: str,
        scope: str = "openid profile email",
    ) -> None:
        self.issuer = issuer
        self.client_id = client_id
        self.redirect_uri = redirect_uri
        self.scope = scope
        self.state = str(uuid.uuid4())

    @property
    def _auth_url(self) -> str:
        params = {
            "response_type": "id_token token",
            "client_id": self.client_id,
            "state": self.state,
            "redirect_uri": self.redirect_uri,
            "scope": self.scope,
            "nonce": self.state,
        }
        return f"{self.issuer}/authorize?{urlencode(params)}"

    @staticmethod
    def get_cookies(cookies: list[dict[str, str]]) -> str:
        return "; ".join(
            f"{cookie['name']}={cookie['value']}"
            for cookie in cookies
            if "localhost" in cookie["domain"]
        )

    @staticmethod
    def get_token(fragment: dict[str, list[str]], cookies: str) -> TokenResponse:
        return TokenResponse.from_fragment(fragment, cookies)

    def login(
        self,
        username: str,
        password: str,
        driver: Type[BaseDriver],
        headless: bool = True,
    ) -> TokenResponse:
        """Perform UI login using the given driver."""
        with driver(headless=headless) as browser:
            print(self._auth_url)
            browser.open(self._auth_url)
            browser.disable_animations()

            browser.send_keys_when_ready(
                "css selector", '[data-cy="input_login"]', username
            )
            browser.click_when_ready("css selector", '[data-cy="button_login-next"]')

            browser.send_keys_when_ready(
                "css selector", '[data-cy="input_password"]', password
            )
            browser.click_when_ready("css selector", '[data-cy="button_login"]')

            browser.wait_for_condition(
                lambda d: d.execute_script("return window.location.hash") != ""
            )

            cookie = self.get_cookies(browser.cookies)
            return self.get_token(browser.location_hash_tokens, cookie)
