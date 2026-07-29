from app.agents.tools.market_tool import fetch_market_data
from app.agents.tools.ratios_tool import calculate_financial_ratios

# tool: compare multiple companies on the same set of metrics --------------
def compare_companies(tickers: list[str]) -> dict:
    market = fetch_market_data(tickers)
    ratios = {t: calculate_financial_ratios(t) for t in tickers}
    return {
        "tickers": tickers,
        "market": market,
        "ratios": ratios,
    }
