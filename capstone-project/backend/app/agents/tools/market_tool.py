import yfinance as yf

# tool: fetch live market data for one or more tickers ---------------------
def fetch_market_data(tickers: list[str]) -> dict:
    result = {}
    for t in tickers:
        info = yf.Ticker(t).fast_info
        result[t] = {
            "price": info.get("lastPrice"),
            "market_cap": info.get("marketCap"),
            "volume": info.get("lastVolume"),
        }
    return result
