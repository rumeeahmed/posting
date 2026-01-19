import re
from pathlib import Path

import httpx
from posting import Posting, RequestModel

from cp_auth_token_generator.selenium_driver import SeleniumDriver
from cp_auth_token_generator.login import Login
from cp_auth_token_generator.settings import Settings
from cp_auth_token_generator.cp_token import AccessToken


def _refresh_auth_token(posting: Posting, settings: Settings) -> None:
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
        headless=True,
    )

    posting.set_variable("auth_token", token.access_token)
    posting.set_variable("cookie", token.cookie)


def _ensure_valid_auth_token(posting: Posting, settings: Settings) -> None:
    auth_token = posting.get_variable("auth_token")
    if not auth_token or auth_token == "none":
        posting.notify("no auth token found, refreshing")
        _refresh_auth_token(posting, settings)
        return None

    access_token = AccessToken.from_access_token(str(auth_token))
    if access_token.expired or access_token.aud not in settings.url:
        posting.notify("token expired, refreshing")
        _refresh_auth_token(posting, settings)

    return None


def _apply_request_overrides(request: RequestModel, settings: Settings) -> None:
    url_override = next(
        (p.value for p in request.path_params if p.name == "url"),
        None,
    )
    username_override = next(
        (h.value for h in request.headers if h.name == "username"),
        None,
    )
    password_override = next(
        (h.value for h in request.headers if h.name == "password"),
        None,
    )

    if url_override:
        settings.url = url_override
    if username_override:
        settings.cp_username = username_override
    if password_override:
        settings.cp_password = password_override


def setup(posting: Posting) -> None:
    token = posting.get_variable("auth_token", None)
    if not token:
        posting.set_variable("auth_token", "none")

    cookie = posting.get_variable("cookie", None)
    if not cookie:
        posting.set_variable("cookie", None)


def on_request(request: RequestModel, posting: Posting) -> None:
    settings = Settings()
    _apply_request_overrides(request, settings)
    _ensure_valid_auth_token(posting, settings)


def on_response(response: httpx.Response, posting: Posting) -> None:
    content_disp = response.headers.get("Content-Disposition", "")
    if "attachment" in content_disp.lower():
        # Try to extract filename from header
        match = re.search(
            r'filename\*?=(?:UTF-8\'\')?"?([^\";]+)"?', content_disp, re.IGNORECASE
        )
        if match:
            filename = match.group(1)
        else:
            filename = "downloaded_file"

        # Path to Downloads folder
        downloads_dir = Path.home() / "Downloads/posting_files"
        downloads_dir.mkdir(parents=True, exist_ok=True)

        file_path = downloads_dir / filename
        with open(file_path, "wb") as f:
            f.write(response.content)

        posting.notify(f"File saved to: {file_path}")
