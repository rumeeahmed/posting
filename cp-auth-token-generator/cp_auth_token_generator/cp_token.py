from __future__ import annotations

import datetime

import jwt
from pydantic import BaseModel


class TokenResponse(BaseModel):
    token_type: str
    id_token: str
    access_token: str
    state: str
    expires_in: int
    cookie: str

    @classmethod
    def from_fragment(
        cls, fragment: dict[str, list[str]], cookie: str
    ) -> TokenResponse:
        return cls(
            token_type=fragment["token_type"][0],
            id_token=fragment["id_token"][0],
            access_token=fragment["access_token"][0],
            state=fragment["state"][0],
            expires_in=int(fragment["expires_in"][0]),
            cookie=cookie,
        )


class AccessToken(BaseModel):
    aud: str
    client_id: str
    cmp_sub: str
    cp_grant_type: str
    cp_origin: str
    exp: datetime.datetime
    iat: datetime.datetime
    fgp_hash: str
    iss: str
    jti: str
    scope: str
    sub: str

    @classmethod
    def from_token_response(cls, token_response: TokenResponse) -> AccessToken:
        payload = jwt.decode(
            token_response.access_token, options={"verify_signature": False}
        )
        return cls(
            aud=payload["aud"],
            client_id=payload["client_id"],
            cmp_sub=payload["cmp_sub"],
            cp_grant_type=payload["cp_grant_type"],
            cp_origin=payload["cp_origin"],
            exp=datetime.datetime.fromtimestamp(
                payload["exp"], tz=datetime.timezone.utc
            ),
            iat=datetime.datetime.fromtimestamp(
                payload["iat"], tz=datetime.timezone.utc
            ),
            fgp_hash=payload["fgp_hash"],
            iss=payload["iss"],
            jti=payload["jti"],
            scope=payload["scope"],
            sub=payload["sub"],
        )

    @classmethod
    def from_access_token(cls, access_token: str) -> AccessToken:
        payload = jwt.decode(access_token, options={"verify_signature": False})
        return cls(
            aud=payload["aud"],
            client_id=payload["client_id"],
            cmp_sub=payload["cmp_sub"],
            cp_grant_type=payload["cp_grant_type"],
            cp_origin=payload["cp_origin"],
            exp=datetime.datetime.fromtimestamp(
                payload["exp"], tz=datetime.timezone.utc
            ),
            iat=datetime.datetime.fromtimestamp(
                payload["iat"], tz=datetime.timezone.utc
            ),
            fgp_hash=payload["fgp_hash"],
            iss=payload["iss"],
            jti=payload["jti"],
            scope=payload["scope"],
            sub=payload["sub"],
        )

    @property
    def expired(self) -> bool:
        exp_aware = (
            self.exp
            if self.exp.tzinfo
            else self.exp.replace(tzinfo=datetime.timezone.utc)
        )
        return datetime.datetime.now(tz=datetime.timezone.utc) >= exp_aware
