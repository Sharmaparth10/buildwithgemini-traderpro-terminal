import io
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplfinance as mpf
import pandas as pd
import yfinance as yf
from google.cloud import storage
from google.genai import types
from google.adk.tools import ToolContext

PROJECT_ID = "qwiklabs-gcp-03-cc5fb095adb6"
GCS_BUCKET_NAME = "traderpro-charts-cc5fb095adb6"


def fetch_real_market_quote(ticker: str) -> str:
    """Fetch real live quote, daily change %, 50/200 day simple moving averages, and 14-day RSI for any stock or crypto.

    Args:
        ticker: Symbol e.g. NVDA, AAPL, BTC-USD.

    Returns:
        Summary of live price, change %, SMAs, and RSI indicator.
    """
    try:
        t = yf.Ticker(ticker)
        df = t.history(period="1y")
        if df.empty:
            return f"Error: No market data returned for ticker {ticker}."

        latest_price = float(df["Close"].iloc[-1])
        prev_close = float(df["Close"].iloc[-2]) if len(df) > 1 else latest_price
        pct_change = ((latest_price - prev_close) / prev_close) * 100.0

        sma_50 = float(df["Close"].rolling(window=50).mean().iloc[-1]) if len(df) >= 50 else latest_price
        sma_200 = float(df["Close"].rolling(window=200).mean().iloc[-1]) if len(df) >= 200 else latest_price

        # Calculate 14-day RSI
        delta = df["Close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = float(100 - (100 / (1 + rs)).iloc[-1])

        return (
            f"Market Quote for {ticker.upper()}:\n"
            f"- Price: ${latest_price:.2f} ({pct_change:+.2f}%)\n"
            f"- 50-day SMA: ${sma_50:.2f}\n"
            f"- 200-day SMA: ${sma_200:.2f}\n"
            f"- 14-day RSI: {rsi:.1f}"
        )
    except Exception as e:
        return f"Error fetching quote for {ticker}: {str(e)}"


def fetch_ticker_news_catalysts(ticker: str) -> str:
    """Fetch recent live news headlines and publisher info for sentiment evaluation.

    Args:
        ticker: Symbol e.g. NVDA, TSLA.

    Returns:
        List of news headlines, publishers, and links.
    """
    try:
        t = yf.Ticker(ticker)
        news = t.news
        if not news:
            return f"No recent news catalysts found for {ticker}."

        headlines = []
        for item in news[:5]:
            title = item.get("title") or item.get("content", {}).get("title", "No Title")
            publisher = item.get("publisher") or item.get("provider", {}).get("displayName", "Market Source")
            headlines.append(f"- [{publisher}] {title}")

        return f"Recent News Catalysts for {ticker.upper()}:\n" + "\n".join(headlines)
    except Exception as e:
        return f"Error fetching news for {ticker}: {str(e)}"


def generate_technical_chart_image(ticker: str, period: str = "3m", tool_context: ToolContext = None) -> str:
    """Generate a candlestick chart with Moving Averages using mplfinance and upload to public GCS.

    Args:
        ticker: Stock or crypto symbol.
        period: Timeframe e.g. '1m', '3m', '6m', '1y'.
        tool_context: ADK ToolContext provided automatically by the runner to save artifacts.

    Returns:
        Public GCS HTTPS URL of the candlestick chart image.
    """
    try:
        t = yf.Ticker(ticker)
        df = t.history(period=period)
        if df.empty:
            return f"Error: No data to chart for {ticker}."

        buf = io.BytesIO()
        mpf.plot(
            df,
            type="candle",
            style="charles",
            title=f"{ticker.upper()} - {period.upper()} Technical Chart",
            mav=(20, 50),
            volume=True,
            savefig=dict(fname=buf, format="png", dpi=100),
        )
        buf.seek(0)
        image_bytes = buf.getvalue()

        timestamp = int(time.time())
        filename = f"{ticker.upper()}_{timestamp}.png"
        blob_name = f"charts/{filename}"

        # 1. Save artifact for Playground Artifacts Panel if tool_context is provided
        if tool_context is not None:
            artifact_part = types.Part.from_bytes(
                data=image_bytes,
                mime_type="image/png",
            )
            tool_context.save_artifact(filename=filename, artifact=artifact_part)

        # 2. Upload image to public GCS bucket
        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(GCS_BUCKET_NAME)
        blob = bucket.blob(blob_name)
        blob.upload_from_string(image_bytes, content_type="image/png")

        public_url = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}/{blob_name}"
        return f"Successfully generated technical chart for {ticker.upper()}! Public URL: {public_url}"
    except Exception as e:
        return f"Error generating chart for {ticker}: {str(e)}"
