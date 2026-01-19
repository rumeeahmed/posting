import json
import os
import time


from cp_auth_token_generator.playwright_driver import PlaywrightDriver
from cp_auth_token_generator.selenium_driver import SeleniumDriver
from cp_auth_token_generator.cp_token import AccessToken, TokenResponse
from cp_auth_token_generator.login import Login
from cp_auth_token_generator.settings import Settings

TOKEN_FILE = "/home/rahmed/.local/share/posting/default/cp-auth-token-generator/access_token.json"


def save_token(token_response: TokenResponse) -> None:
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(token_response.model_dump(), f)


def load_token() -> TokenResponse | None:
    if not os.path.exists(TOKEN_FILE):
        return None
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            return TokenResponse.model_validate(json.load(f))
    except (json.JSONDecodeError, OSError):
        return None


def main() -> None:
    settings = Settings()
    token = load_token()

    if token:
        access_token = AccessToken.from_token_response(token)
        if not access_token.expired and access_token.aud in settings.url:
            print("[INFO] Using saved token")

    else:
        print("[INFO] Generating Token")
        login = Login(
            issuer=settings.issuer,
            client_id=settings.client_id,
            redirect_uri=settings.redirect_uri,
            scope=settings.scope,
        )
        token = login.login(
            username=settings.cp_username,
            password=settings.cp_password,
            driver=SeleniumDriver,
            headless=settings.headless_login,
        )
        save_token(token)

    print(token.access_token)
    print(token.cookie)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main()
    end_time = time.perf_counter()
    print(f"\n[INFO] Total runtime: {end_time - start_time:.2f} seconds")
