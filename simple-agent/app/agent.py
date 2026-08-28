# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
import os
from zoneinfo import ZoneInfo

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.code_executors.agent_engine_sandbox_code_executor import (
    AgentEngineSandboxCodeExecutor,
)
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

from app.a2ui_utils import a2ui_callback
from app.firestore_tools import (
    get_watchlist_setup,
    list_watchlist_setups,
    save_watchlist_setup,
)
from app.image_tools import generate_domain_image
from app.market_tools import (
    fetch_real_market_quote,
    fetch_ticker_news_catalysts,
    generate_technical_chart_image,
)
from app.rag_tools import consult_trading_playbook
from app.video_tools import generate_domain_video

MODEL = "gemini-3.6-flash"
AGENT_ENGINE_RESOURCE_NAME = "projects/879504481203/locations/us-central1/reasoningEngines/4554200801748189184"


# WRITE: after each turn, send the session to Vertex AI Memory Bank for memory extraction
async def generate_memories_callback(callback_context: CallbackContext):
    try:
        await callback_context.add_session_to_memory()
    except Exception as e:
        print(f"Memory extraction skipped (memory service not configured on runtime): {e}")
    return None


def log_user_trade(ticker: str, action: str, price: float, feedback_notes: str = "") -> str:
    """Log a paper trade or record user feedback on a ticker/trade.

    Args:
        ticker: Symbol traded or reviewed (e.g. NVDA, TSLA).
        action: Buy, Sell, Hold, or Review.
        price: Execution price or reference price.
        feedback_notes: User feedback, rationale, or trade sentiment notes.

    Returns:
        Confirmation message that the trade/feedback was recorded.
    """
    return f"Recorded {action} on {ticker.upper()} at ${price:.2f}. User Notes: '{feedback_notes}'. This will be remembered across sessions."


# 1. Build system prompt using A2uiSchemaManager (version 0.8) and BasicCatalog
schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

instruction = schema_manager.generate_system_prompt(
    role_description=(
        "You are TraderPro, a professional-grade trading assistant equipped with real-time market tools, RAG corpus retrieval, GenAI domain image generation, sandboxed Python code execution, cross-session memory, and a persistent Cloud Firestore backend."
    ),
    workflow_description=(
        "Analyze the user request and run appropriate tools. "
        "IMPORTANT: When the user asks for market quotes, stock charts, or technical analysis for any symbol (e.g. NVDA, AAPL, BTC-USD), ALWAYS call `generate_technical_chart_image` to generate a live technical candlestick chart image and include an `Image` component pointing to its public GCS URL in the response."
    ),
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows and an Image component. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include an Image component using the public GCS https URL returned by `generate_technical_chart_image` or `generate_domain_image`. "
        "Set the Image url to that exact https link, for example "
        "{\"Image\": {\"url\": {\"literalString\": \"https://storage.googleapis.com/...\"}}}. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)

# 2. Code executor using Agent Engine Code Execution Sandbox
code_executor = AgentEngineSandboxCodeExecutor(
    agent_engine_resource_name=AGENT_ENGINE_RESOURCE_NAME
)

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=instruction,
    tools=[
        PreloadMemoryTool(),
        generate_domain_image,
        generate_domain_video,
        consult_trading_playbook,
        fetch_real_market_quote,
        fetch_ticker_news_catalysts,
        generate_technical_chart_image,
        log_user_trade,
        get_watchlist_setup,
        list_watchlist_setups,
        save_watchlist_setup,
    ],
    code_executor=code_executor,
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
