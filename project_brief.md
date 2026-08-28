# My agent: TraderPro (Technical & Catalyst Intelligence Agent)
One-liner: A conversational trading agent that helps active traders discover high-probability trade setups, analyze technical indicators, and evaluate market news sentiment with an interactive catalog of watchlists and trade cards.

Tool coverage:
- Memory: Trader's risk parameters (e.g. 2% max risk per trade), preferred asset classes (stocks/crypto), active watchlists, and indicator preferences (RSI, MACD, MAs).
- Tools: Market price fetcher, technical indicator calculator (RSI, MACD, SMA/EMA, Support/Resistance), news catalyst & sentiment scorer, and paper trade logger.
- Catalog/UI: Active Watchlist Table, Trade Setup Cards (Entry, Stop-Loss, Targets, R:R ratio), and Catalyst News Breakdown Cards.
- Image gen: Technical chart visualizations with overlay indicators and visual market sentiment cards.
- Sandbox: Risk-adjusted position sizing calculator, Risk/Reward ratio calculation, and portfolio performance analytics.

Core rails (everyone): memory, tools, eval, deploy, frontend
My stretch menu (pick later): A2UI trade cards & tables, chart image generator, quantitative position sizing calculator.
First eval question: "What is the technical breakdown and catalyst sentiment for NVDA, and what would a 2% risk trade setup look like?"
