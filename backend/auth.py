import jwt
import requests
from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from config import settings

security = HTTPBearer()

class Auth0JWKS:
    """Helper class to fetch and cache Auth0 Public Keys for JWT verification."""
    def __init__(self, domain: str):
        self.domain = domain
        self.jwks_url = f"https://{domain}/.well-known/jwks.json"
        self._keys: Optional[dict] = None

    def get_key(self, kid: str):
        if not self._keys:
            try:
                response = requests.get(self.jwks_url, timeout=5)
                response.raise_for_status()
                self._keys = response.json()
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"Unable to fetch Auth0 public keys: {str(e)}"
                )

        for key in self._keys.get("keys", []):
            if key.get("kid") == kid:
                return jwt.algorithms.RSAAlgorithm.from_jwk(key)
        
        # Refresh cache once if key kid not found
        try:
            response = requests.get(self.jwks_url, timeout=5)
            self._keys = response.json()
            for key in self._keys.get("keys", []):
                if key.get("kid") == kid:
                    return jwt.algorithms.RSAAlgorithm.from_jwk(key)
        except Exception:
            pass

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Public key not found in Auth0 JWKS"
        )

auth0_jwks = Auth0JWKS(settings.AUTH0_DOMAIN)

def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> str:
    """
    Validates Auth0 JWT Bearer Token and returns the authenticated user's ID ('sub').
    Raises 401 Unauthorized for invalid/expired tokens or invalid signatures.
    """
    token = credentials.credentials
    try:
        unverified_header = jwt.get_unverified_header(token)
    except jwt.DecodeError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid JWT header format"
        )

    kid = unverified_header.get("kid")
    if not kid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="JWT header missing 'kid' claim"
        )

    public_key = auth0_jwks.get_key(kid)

    try:
        payload = jwt.decode(
            token,
            public_key,
            algorithms=settings.AUTH0_ALGORITHMS,
            audience=settings.AUTH0_API_AUDIENCE,
            issuer=f"https://{settings.AUTH0_DOMAIN}/"
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token signature has expired"
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(e)}"
        )

    sub = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload missing 'sub' claim"
        )

    return sub
