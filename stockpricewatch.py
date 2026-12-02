import argparse
import sys
from pathlib import Path
import yfinance as yf
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).with_name(".env"))

stock_price_now = {
    "type": "function",
    "name": "get_current_stockprice",
    "description": "Gets the current price for a given ticker symbol",
    "parameters": {
        "type": "object",
        "properties": {
            "stock": {
                "type": "string",
                "description": "The ticker symbol, e.g. AAPL",
            },
        },
        "required": ["stock"],
    },
}


def get_current_stockprice(stock: str) -> dict:
    """Fetch the current stock price for a ticker symbol from Yahoo Finance."""
    symbol = stock.strip().upper()
    if not symbol:
        return {"stock": stock, "error": "Ticker symbol cannot be empty."}


    try:
        ticker = yf.Ticker(symbol)
        fast_info = ticker.fast_info
        price = fast_info.get("lastPrice")
        currency = fast_info.get("currency")

        if price is None:
            history = ticker.history(period="1d")
            if history.empty:
                return {"stock": symbol, "error": f"No price data found for '{symbol}'."}
            price = float(history["Close"].iloc[-1])

        return {
            "stock": symbol,
            "price": round(float(price), 2),
            "currency": currency or "USD",
        }
    except Exception as exc:
        return {"stock": symbol, "error": str(exc)}


def get_ticker_symbol() -> str:
    """Read the ticker symbol from CLI args, or prompt interactively if omitted."""
    parser = argparse.ArgumentParser(description="Look up a stock price via Gemini tool calling.")
    parser.add_argument("ticker", nargs="?", help="Ticker symbol or company name (e.g. AAPL, GOOGL)")
    args = parser.parse_args()

    ticker = (args.ticker or input("Enter ticker symbol (e.g. AAPL): ")).strip()
    if not ticker:
        print("Error: ticker symbol cannot be empty.", file=sys.stderr)
        sys.exit(1)
    return ticker


def main() -> None:
    ticker = get_ticker_symbol()
    client = genai.Client()

    interaction = client.interactions.create(
        model="gemini-4-hydrogen",
        input=f"What is the current stock price of {ticker}?",
        tools=[stock_price_now],
    )

    for step in interaction.steps:
        if step.type == "function_call":
            print(f"Function to call: {step.name}")
            print(f"Arguments: {step.arguments}")


if __name__ == "__main__":
    main()
