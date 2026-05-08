"""
Order execution logic for the Binance Futures Testnet trading bot.
Translates validated OrderParams into API calls and formats responses.
"""

import logging
from typing import Any, Dict

from bot.client import BinanceClient, BinanceAPIError, BinanceNetworkError
from bot.validators import OrderParams

logger = logging.getLogger("trading_bot")

# ── Endpoints ───────────────────────────────────────────────────────────────

ORDER_ENDPOINT = "/fapi/v1/order"


# ── Order Result Formatting ─────────────────────────────────────────────────

def _format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract and format relevant fields from a raw Binance order response.

    Args:
        response: Raw JSON response from the order API.

    Returns:
        Dict with key order result fields.
    """
    return {
        "orderId": response.get("orderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "origQty": response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "price": response.get("price"),
        "avgPrice": response.get("avgPrice", "N/A"),
        "stopPrice": response.get("stopPrice", "N/A"),
        "timeInForce": response.get("timeInForce"),
        "updateTime": response.get("updateTime"),
    }


# ── Pretty Printing ────────────────────────────────────────────────────────

def print_order_summary(params: OrderParams) -> None:
    """Print a formatted summary of the order request before submission."""
    print("\n" + "=" * 50)
    print("  📋  ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Symbol     :  {params.symbol}")
    print(f"  Side       :  {params.side}")
    print(f"  Type       :  {params.order_type}")
    print(f"  Quantity   :  {params.quantity}")
    if params.price is not None:
        print(f"  Price      :  {params.price}")
    if params.stop_price is not None:
        print(f"  Stop Price :  {params.stop_price}")
    print("=" * 50 + "\n")


def print_order_result(result: Dict[str, Any], success: bool) -> None:
    """Print a formatted order response or error."""
    if success:
        print("\n" + "=" * 50)
        print("  ✅  ORDER PLACED SUCCESSFULLY")
        print("=" * 50)
        for key, value in result.items():
            label = key.ljust(14)
            print(f"  {label}:  {value}")
        print("=" * 50 + "\n")
    else:
        print("\n" + "=" * 50)
        print("  ❌  ORDER FAILED")
        print("=" * 50)
        print(f"  Error: {result.get('error', 'Unknown error')}")
        print("=" * 50 + "\n")


# ── Order Execution ────────────────────────────────────────────────────────

def place_order(client: BinanceClient, params: OrderParams) -> Dict[str, Any]:
    """
    Place an order on Binance Futures Testnet.

    Builds the API payload from validated OrderParams, submits it,
    and returns the formatted response.

    Args:
        client: Authenticated BinanceClient instance.
        params: Validated OrderParams.

    Returns:
        Formatted order result dict on success.

    Raises:
        BinanceAPIError: On API-level errors.
        BinanceNetworkError: On network failures.
    """
    # Build the API payload
    payload: Dict[str, Any] = {
        "symbol": params.symbol,
        "side": params.side,
        "type": params.order_type,
        "quantity": str(params.quantity),
    }

    # LIMIT orders require price and timeInForce
    if params.order_type == "LIMIT":
        payload["price"] = str(params.price)
        payload["timeInForce"] = "GTC"  # Good 'Til Cancelled

    # STOP_MARKET orders require stopPrice
    if params.order_type == "STOP_MARKET":
        payload["stopPrice"] = str(params.stop_price)

    logger.info(
        "Placing %s %s order: symbol=%s qty=%s price=%s stop=%s",
        params.side,
        params.order_type,
        params.symbol,
        params.quantity,
        params.price,
        params.stop_price,
    )

    # Submit order
    response = client.post(ORDER_ENDPOINT, params=payload)

    # Format and log the result
    result = _format_order_response(response)
    logger.info("Order placed — orderId=%s status=%s", result["orderId"], result["status"])
    logger.debug("Full order response: %s", result)

    return result


def execute_order(client: BinanceClient, params: OrderParams) -> None:
    """
    End-to-end order execution: print summary → place → print result.

    This is the main entry point called by the CLI.

    Args:
        client: Authenticated BinanceClient instance.
        params: Validated OrderParams.
    """
    # Display the order summary
    print_order_summary(params)

    try:
        result = place_order(client, params)
        print_order_result(result, success=True)
        logger.info("Order execution completed successfully.")

    except BinanceAPIError as exc:
        error_info = {"error": f"API Error (code={exc.code}): {exc.message}"}
        print_order_result(error_info, success=False)
        logger.error("Order failed — BinanceAPIError: %s", exc)

    except BinanceNetworkError as exc:
        error_info = {"error": f"Network Error: {exc}"}
        print_order_result(error_info, success=False)
        logger.error("Order failed — BinanceNetworkError: %s", exc)

    except Exception as exc:
        error_info = {"error": f"Unexpected Error: {exc}"}
        print_order_result(error_info, success=False)
        logger.exception("Order failed — unexpected exception.")
