# 📈 TraderPro Terminal · Technical & Catalyst Intelligence Agent

> A professional-grade, conversational trading assistant built on **Google Cloud Agent Platform** and **ADK**. TraderPro helps active traders discover high-probability trade setups, analyze technical indicators, evaluate market news catalysts, and manage risk parameters through interactive A2UI trade cards and real-time market data.

<div align="center">

![TraderPro Terminal Demo](demo.gif)

<sub>*Live demonstration of TraderPro rendering technical indicator charts, calculating live market metrics, and managing persistent trade setups.*</sub>

</div>

---

## 🌟 Key Features

- 📈 **Real-Time Market Quotes & Indicators**: Instant live stock and crypto data with calculated 14-day RSI, 50-day SMA, and 200-day SMA.
- 📊 **Automated Technical Candlestick Charts**: Dynamic generation of technical candlestick charts with moving average overlays using `mplfinance`.
- 🗄️ **Persistent Trade Watchlists**: Save, query, and manage trade setups (Entry, Stop-Loss, Targets, R:R ratios) stored in Cloud Firestore.
- 📰 **News Catalyst & Sentiment Scoring**: Fetch live financial news headlines and publisher analysis to evaluate sentiment drivers.
- 🛡️ **Institutional Trading Playbook RAG**: Grounded answers on position sizing rules and risk management guidelines via Vertex AI RAG Engine.
- 🎬 **Omni Model Video Generation**: Generates 3-second market breakdown videos using Google's `gemini-omni-flash-preview` model in the `global` region.
- 🎨 **GenAI Visual Market Sentiment**: Creates custom domain visual assets using Imagen (`gemini-3.1-flash-lite-image`).
- 🧪 **Risk-Adjusted Position Sizing Sandbox**: Executes Python calculations in a secure sandbox to determine optimal position sizes based on trader risk rules.

---

## ☁️ Google Cloud & Agent Platform Tools Used

TraderPro leverages a comprehensive suite of Google Cloud services and ADK features:

| Tool / Service | Purpose & Usage |
|---|---|
| 🧠 **Vertex AI Memory Bank** | Remembers trader preferences, risk tolerances (e.g. 2% max risk), and favorite asset classes across sessions. |
| 🗄️ **Cloud Firestore** | Persistent document database storing active watchlist trade setups, entry/exit targets, and trading logs. |
| 🖼️ **Google Cloud Storage (GCS)** | Public storage bucket (`traderpro-charts-cc5fb095adb6`) for generated technical charts, images, and Omni market videos. |
| 📖 **Vertex AI RAG Engine** | Grounded document retrieval over institutional trading playbook guidelines. |
| 🎨 **GenAI Media Generation** | `gemini-3.1-flash-lite-image` (domain images) & `gemini-omni-flash-preview` (Omni market videos). |
| 🧪 **Code Execution Sandbox** | Sandboxed Python execution for quantitative risk-reward and position sizing analytics. |
| 🪟 **A2UI Rendering Engine** | Native agent-first UI (Cards, Columns, Rows, Text, Images) for structured trade setups. |
| 🌐 **Agent Runtime & Cloud Run** | Deployed on Vertex AI Reasoning Engine with a custom FastAPI chat proxy deployed to Cloud Run. |

---

## 📂 Project Architecture

```text
simple-agent/
├── app/                        # Core Agent & Tools
│   ├── agent.py               # Root ADK agent configuration & A2UI instructions
│   ├── market_tools.py        # Live yfinance market quotes & mplfinance chart generator
│   ├── firestore_tools.py     # Cloud Firestore watchlist & trade logger tools
│   ├── rag_tools.py           # Vertex AI RAG Engine playbook retrieval
│   ├── image_tools.py         # GenAI image generator & GCS uploader
│   ├── video_tools.py         # Google Omni (gemini-omni-flash-preview) video generator
│   └── a2ui_utils.py          # A2UI card renderer callbacks
├── frontend/                  # Web Chat UI & FastAPI Proxy
│   ├── main.py                # FastAPI proxy connecting browser to Agent Engine
│   └── static/index.html      # Responsive Dark-Teal UI with A2UI renderer & image viewer
├── demo.gif                   # Looping demo recording of TraderPro in action
└── deployment_metadata.json   # Reasoning Engine deployment metadata
```

---

## 🚀 Running & Deploying

### 1. Local Development
Start the local FastAPI chat proxy:
```bash
cd frontend
export AGENT_ENGINE_RESOURCE_NAME="projects/879504481203/locations/us-central1/reasoningEngines/8631084364425330688"
export AGENT_DIRECTORY="app"
export PORT=8080
python3 main.py
```
Open `http://localhost:8080` in your browser.

### 2. Cloud Run Deployment
Deploy the frontend service to Cloud Run:
```bash
gcloud run deploy traderpro-frontend \
  --source frontend \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars AGENT_ENGINE_RESOURCE_NAME="projects/879504481203/locations/us-central1/reasoningEngines/8631084364425330688",AGENT_DIRECTORY="app"
```
