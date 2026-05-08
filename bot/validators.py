"""
Input validation for trading bot parameters.
Validates symbols, sides, order types, quantities, and prices
before they reach the API layer.
"""

import logging
import re
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger("trading_bot")

# ── Constants ───────────────────────────────────────────────────────────────

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_MARKET")
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,20}USDT$")


# ── Data Classes ────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class OrderParams:
    """Validated, immutable order parameters."""
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None


# ── Validation Errors ───────────────────────────────────────────────────────

class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


# ── Validator Functions ─────────────────────────────────────────────────────

def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise the trading symbol.

    Args:
        symbol: Raw symbol string from user input.

    Returns:
        Uppercased, validated symbol string.

    Raises:
        ValidationError: If the symbol format is invalid.
    """
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. "
            f"Expected format: <BASE>USDT (e.g. BTCUSDT, ETHUSDT)."
        )
    logger.debug("Symbol validated: %s", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: Raw side string (BUY or SELL).

    Returns:
        Uppercased, validated side string.

    Raises:
        ValidationError: If the side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    logger.debug("Side validated: %s", side)
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Raw order type string.

    Returns:
        Uppercased, validated order type string.

    Raises:
        ValidationError: If the order type is unsupported.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    logger.debug("Order type validated: %s", order_type)
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Args:
        quantity: Order quantity as a float.

    Returns:
        Validated quantity.

    Raises:
        ValidationError: If quantity is not positive.
    """
    if quantity <= 0:
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number."
        )
    logger.debug("Quantity validated: %s", quantity)
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the price parameter.

    - Required for LIMIT orders.
    - Ignored for MARKET orders.

    Args:
        price: Price value (may be None).
        order_type: The validated order type.

    Returns:
        Validated price or None.

    Raises:
        ValidationError: If price is required but missing or invalid.
    """
    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise ValidationError(
                "Price is required for LIMIT orders and must be a positive number."
            )
        logger.debug("Price validated: %s", price)
        return price

    if order_type == "STOP_MARKET":
        # Price is not used for STOP_MARKET — stop_price is used instead
        return None

    # MARKET orders don't use price
    if price is not None:
        logger.info("Price is ignored for %s orders.", order_type)
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the stop price parameter (for STOP_MARKET orders).

    Args:
        stop_price: Stop price value (may be None).
        order_type: The validated order type.

    Returns:
        Validated stop price or None.

    Raises:
        ValidationError: If stop price is required but missing or invalid.
    """
    if order_type == "STOP_MARKET":
        if stop_price is None or stop_price <= 0:
            raise ValidationError(
                "Stop price is required for STOP_MARKET orders and must be a positive number."
            )
        logger.debug("Stop price validated: %s", stop_price)
        return stop_price

    if stop_price is not None:
        logger.info("Stop price is ignored for %s orders.", order_type)
    return None


def validate_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> OrderParams:
    """
    Validate all order parameters and return an OrderParams instance.

    Args:
        symbol: Trading pair symbol.
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP_MARKET.
        quantity: Order quantity.
        price: Limit price (optional).
        stop_price: Stop price for STOP_MARKET (optional).

    Returns:
        Validated OrderParams dataclass.

    Raises:
        ValidationError: If any parameter fails validation.
    """
    v_symbol = validate_symbol(symbol)
    v_side = validate_side(side)
    v_type = validate_order_type(order_type)
    v_qty = validate_quantity(quantity)
    v_price = validate_price(price, v_type)
    v_stop = validate_stop_price(stop_price, v_type)

    params = OrderParams(
        symbol=v_symbol,
        side=v_side,
        order_type=v_type,
        quantity=v_qty,
        price=v_price,
        stop_price=v_stop,
    )
    logger.info("All parameters validated successfully.")
    return params
