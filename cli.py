#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Supports both command-line arguments and an interactive menu mode.
Uses Typer for argument parsing and Rich for enhanced terminal output.
"""

import os
import sys

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.text import Text

from bot.client import BinanceClient
from bot.logging_config import setup_logging
from bot.orders import execute_order
from bot.validators import validate_order, ValidationError

# ── App Setup ───────────────────────────────────────────────────────────────

app = typer.Typer(
    name="trading-bot",
    help="🤖 Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP_MARKET orders.",
    add_completion=False,
    rich_markup_mode="rich",
)
console = Console()


# ── Helper: Load Credentials ───────────────────────────────────────────────

def _get_credentials() -> tuple[str, str]:
    """
    Load API credentials from environment variables.

    Returns:
        Tuple of (api_key, api_secret).

    Raises:
        typer.Exit: If credentials are missing.
    """
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        console.print(
            Panel(
                "[bold red]Missing API Credentials[/bold red]\n\n"
                "Set the following environment variables before running:\n"
                "  [cyan]export BINANCE_API_KEY='your_api_key'[/cyan]\n"
                "  [cyan]export BINANCE_API_SECRET='your_api_secret'[/cyan]",
                title="⚠️  Configuration Error",
                border_style="red",
            )
        )
        raise typer.Exit(code=1)

    return api_key, api_secret


# ── Command: order ──────────────────────────────────────────────────────────

@app.command()
def order(
    symbol: str = typer.Option(
        ...,
        "--symbol", "-s",
        help="Trading pair symbol (e.g. BTCUSDT).",
        rich_help_panel="Order Parameters",
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL.",
        rich_help_panel="Order Parameters",
    ),
    order_type: str = typer.Option(
        ...,
        "--type", "-t",
        help="Order type: MARKET, LIMIT, or STOP_MARKET.",
        rich_help_panel="Order Parameters",
    ),
    quantity: float = typer.Option(
        ...,
        "--quantity", "-q",
        help="Order quantity (e.g. 0.01).",
        rich_help_panel="Order Parameters",
    ),
    price: float = typer.Option(
        None,
        "--price", "-p",
        help="Limit price (required for LIMIT orders).",
        rich_help_panel="Order Parameters",
    ),
    stop_price: float = typer.Option(
        None,
        "--stop-price",
        help="Stop price (required for STOP_MARKET orders).",
        rich_help_panel="Order Parameters",
    ),
):
    """
    Place an order on Binance Futures Testnet.

    Examples:

        # Market order
        python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

        # Limit order
        python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500

        # Stop-Market order
        python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 95000
    """
    logger = setup_logging()

    _print_banner()

    # Validate inputs
    try:
        params = validate_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as exc:
        console.print(f"\n[bold red]Validation Error:[/bold red] {exc}\n")
        logger.error("Validation failed: %s", exc)
        raise typer.Exit(code=1)

    # Get credentials and execute
    api_key, api_secret = _get_credentials()

    with BinanceClient(api_key, api_secret) as client:
        # Quick connectivity check
        if not client.ping():
            console.print("[bold red]Cannot reach Binance API. Check your network.[/bold red]")
            raise typer.Exit(code=1)

        execute_order(client, params)


# ── Command: interactive ────────────────────────────────────────────────────

@app.command()
def interactive():
    """
    Launch interactive menu mode for placing orders.

    Guides you through each parameter with prompts and validation.
    """
    logger = setup_logging()

    _print_banner()
    console.print(
        Panel(
            "[bold cyan]Interactive Order Mode[/bold cyan]\n"
            "Answer the prompts below to configure and place your order.",
            border_style="cyan",
        )
    )

    api_key, api_secret = _get_credentials()

    while True:
        try:
            # Collect inputs interactively
            symbol = Prompt.ask(
                "[bold]Symbol[/bold] (e.g. BTCUSDT)",
                default="BTCUSDT",
            )
            side = Prompt.ask(
                "[bold]Side[/bold]",
                choices=["BUY", "SELL"],
                default="BUY",
            )
            order_type = Prompt.ask(
                "[bold]Order Type[/bold]",
                choices=["MARKET", "LIMIT", "STOP_MARKET"],
                default="MARKET",
            )
            quantity = float(Prompt.ask("[bold]Quantity[/bold]", default="0.01"))

            price = None
            stop_price = None

            if order_type == "LIMIT":
                price = float(Prompt.ask("[bold]Limit Price[/bold]"))

            if order_type == "STOP_MARKET":
                stop_price = float(Prompt.ask("[bold]Stop Price[/bold]"))

            # Validate
            params = validate_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )

            # Confirm
            console.print()
            _print_params_table(params)
            if not Confirm.ask("\n[bold]Place this order?[/bold]", default=True):
                console.print("[yellow]Order cancelled.[/yellow]\n")
                continue

            # Execute
            with BinanceClient(api_key, api_secret) as client:
                if not client.ping():
                    console.print("[bold red]Cannot reach Binance API.[/bold red]")
                    continue
                execute_order(client, params)

        except ValidationError as exc:
            console.print(f"\n[bold red]Validation Error:[/bold red] {exc}\n")
            logger.error("Interactive validation failed: %s", exc)

        except ValueError:
            console.print("[bold red]Invalid number entered. Please try again.[/bold red]\n")

        except KeyboardInterrupt:
            console.print("\n[yellow]Exiting...[/yellow]")
            break

        # Ask to continue
        if not Confirm.ask("\n[bold]Place another order?[/bold]", default=False):
            console.print("[cyan]Goodbye! 👋[/cyan]\n")
            break


# ── Command: ping ───────────────────────────────────────────────────────────

@app.command()
def ping():
    """Test connectivity to the Binance Futures Testnet API."""
    setup_logging()
    _print_banner()

    api_key, api_secret = _get_credentials()

    with BinanceClient(api_key, api_secret) as client:
        if client.ping():
            console.print("[bold green]✅ API is reachable![/bold green]")
            server_time = client.get_server_time()
            console.print(f"[dim]Server time: {server_time}[/dim]\n")
        else:
            console.print("[bold red]❌ API is unreachable.[/bold red]\n")
            raise typer.Exit(code=1)


# ── Command: account ────────────────────────────────────────────────────────

@app.command()
def account():
    """Display Binance Futures Testnet account information."""
    logger = setup_logging()
    _print_banner()

    api_key, api_secret = _get_credentials()

    with BinanceClient(api_key, api_secret) as client:
        try:
            info = client.get_account_info()

            table = Table(title="💰 Account Summary", border_style="cyan")
            table.add_column("Field", style="bold")
            table.add_column("Value", style="green")

            table.add_row("Total Wallet Balance", str(info.get("totalWalletBalance", "N/A")))
            table.add_row("Available Balance", str(info.get("availableBalance", "N/A")))
            table.add_row("Total Unrealised PnL", str(info.get("totalUnrealizedProfit", "N/A")))
            table.add_row("Total Margin Balance", str(info.get("totalMarginBalance", "N/A")))

            console.print()
            console.print(table)
            console.print()

        except Exception as exc:
            console.print(f"[bold red]Error fetching account info:[/bold red] {exc}")
            logger.error("Account info error: %s", exc)
            raise typer.Exit(code=1)


# ── UI Helpers ──────────────────────────────────────────────────────────────

def _print_banner():
    """Print the application banner."""
    banner = Text()
    banner.append("╔══════════════════════════════════════════╗\n", style="bold cyan")
    banner.append("║   🤖  Binance Futures Trading Bot       ║\n", style="bold cyan")
    banner.append("║       Testnet • USDT-M Futures           ║\n", style="dim cyan")
    banner.append("╚══════════════════════════════════════════╝", style="bold cyan")
    console.print(banner)


def _print_params_table(params):
    """Print a Rich table showing order parameters."""
    table = Table(title="Order Preview", border_style="cyan")
    table.add_column("Parameter", style="bold")
    table.add_column("Value", style="green")
    table.add_row("Symbol", params.symbol)
    table.add_row("Side", params.side)
    table.add_row("Type", params.order_type)
    table.add_row("Quantity", str(params.quantity))
    if params.price is not None:
        table.add_row("Price", str(params.price))
    if params.stop_price is not None:
        table.add_row("Stop Price", str(params.stop_price))
    console.print(table)


# ── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app()
