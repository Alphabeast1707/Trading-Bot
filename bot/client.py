"""
Binance Futures Testnet API client.
Handles authentication, request signing, and HTTP communication
with the Binance Futures Testnet REST API.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import httpx

logger = logging.getLogger("trading_bot")

# ── Constants ───────────────────────────────────────────────────────────────

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000
REQUEST_TIMEOUT = 10.0


# ── Exceptions ──────────────────────────────────────────────────────────────

class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(
            f"Binance API Error [{status_code}] (code={code}): {message}"
        )


class BinanceNetworkError(Exception):
    """Raised when a network-level failure occurs."""
    pass


# ── Client ──────────────────────────────────────────────────────────────────

class BinanceClient:
    """
    Low-level HTTP client for the Binance Futures Testnet API.

    Handles HMAC-SHA256 request signing and provides methods
    for authenticated GET/POST requests.
    """

    def __init__(self, api_key: str, api_secret: str):
        """
        Initialise the Binance client.

        Args:
            api_key: Binance Futures Testnet API key.
            api_secret: Binance Futures Testnet API secret.
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self.api_key = api_key
        self.api_secret = api_secret
        self._http = httpx.Client(
            base_url=BASE_URL,
            timeout=REQUEST_TIMEOUT,
            headers={"X-MBX-APIKEY": self.api_key},
        )
        logger.info("BinanceClient initialised (base_url=%s)", BASE_URL)

    # ── Signing ─────────────────────────────────────────────────────────

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add timestamp, recvWindow, and HMAC-SHA256 signature to params.

        Args:
            params: Request parameters to sign.

        Returns:
            Parameters dict with timestamp, recvWindow, and signature added.
        """
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = RECV_WINDOW
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    # ── HTTP helpers ────────────────────────────────────────────────────

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Execute an HTTP request against the Binance API.

        Args:
            method: HTTP method (GET or POST).
            endpoint: API endpoint path.
            params: Query/body parameters.
            signed: Whether to sign the request.

        Returns:
            Parsed JSON response dict.

        Raises:
            BinanceAPIError: On API-level errors.
            BinanceNetworkError: On network failures.
        """
        params = dict(params or {})

        if signed:
            params = self._sign(params)

        logger.debug(
            "API Request  → %s %s | params=%s",
            method.upper(),
            endpoint,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            if method.upper() == "GET":
                response = self._http.get(endpoint, params=params)
            else:
                response = self._http.post(endpoint, params=params)

            logger.debug(
                "API Response ← %s %s | status=%d | body=%s",
                method.upper(),
                endpoint,
                response.status_code,
                response.text[:500],
            )

            data = response.json()

            # Binance returns {"code": ..., "msg": ...} on errors
            if isinstance(data, dict) and "code" in data and data["code"] < 0:
                raise BinanceAPIError(
                    status_code=response.status_code,
                    code=data["code"],
                    message=data.get("msg", "Unknown error"),
                )

            response.raise_for_status()
            return data

        except BinanceAPIError:
            raise
        except httpx.HTTPStatusError as exc:
            logger.error("HTTP status error: %s", exc)
            raise BinanceAPIError(
                status_code=exc.response.status_code,
                code=-1,
                message=str(exc),
            )
        except httpx.RequestError as exc:
            logger.error("Network error: %s", exc)
            raise BinanceNetworkError(f"Network request failed: {exc}")

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = True):
        """Authenticated GET request."""
        return self._request("GET", endpoint, params, signed)

    def post(self, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = True):
        """Authenticated POST request."""
        return self._request("POST", endpoint, params, signed)

    # ── Convenience methods ─────────────────────────────────────────────

    def ping(self) -> bool:
        """Test connectivity to the API."""
        try:
            self._request("GET", "/fapi/v1/ping", signed=False)
            logger.info("API ping successful.")
            return True
        except Exception as exc:
            logger.error("API ping failed: %s", exc)
            return False

    def get_server_time(self) -> int:
        """Get the current server time in milliseconds."""
        data = self._request("GET", "/fapi/v1/time", signed=False)
        return data["serverTime"]

    def get_account_info(self) -> Dict[str, Any]:
        """Retrieve account information (requires signed request)."""
        return self.get("/fapi/v3/account")

    def close(self):
        """Close the underlying HTTP client."""
        self._http.close()
        logger.info("BinanceClient connection closed.")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
