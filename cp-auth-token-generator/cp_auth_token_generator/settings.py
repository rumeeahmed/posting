from uuid import uuid4

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    url: str = "http://localhost:5100"
    client_id: str = "vtQpMimvvb7yPDfXeqr1v1HV4EjtKtWC"
    scope: str = "openid profile email"
    state: str = uuid4().hex
    cp_username: str = "admin@cluepoints.com"
    cp_password: str = "test-admin"
    headless_login: bool = True

    @property
    def issuer(self) -> str:
        return f"{self.url}/admin-service/api/oauth2"

    @property
    def redirect_uri(self) -> str:
        return f"{self.url}/"

    @property
    def nonce(self) -> str:
        return self.state
