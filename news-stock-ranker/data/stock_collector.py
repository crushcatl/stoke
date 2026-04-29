import akshare as ak
from datetime import date


def _to_rankings(df, period: str) -> list[dict]:
    if df is None or df.empty:
        return []
    today = date.today().isoformat()
    results = []
    for i, row in df.head(10).iterrows():
        results.append({
            "date": today,
            "period": period,
            "rank": int(row.get("序号", i + 1)),
            "sector_name": str(row.get("名称", "")),
            "net_inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
            "inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
            "outflow": 0.0,
        })
    return results


def fetch_sector_fund_flow_daily() -> list[dict]:
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="行业资金流")
        return _to_rankings(df, "daily")
    except Exception as e:
        print(f"[StockCollector] daily error: {e}")
        return []


def fetch_sector_fund_flow_weekly() -> list[dict]:
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="5日", sector_type="行业资金流")
        return _to_rankings(df, "weekly")
    except Exception as e:
        print(f"[StockCollector] weekly error: {e}")
        return []


def fetch_sector_fund_flow_monthly() -> list[dict]:
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="10日", sector_type="行业资金流")
        return _to_rankings(df, "monthly")
    except Exception as e:
        print(f"[StockCollector] monthly error: {e}")
        return []


def collect_all_stock_data():
    return {
        "daily": fetch_sector_fund_flow_daily(),
        "weekly": fetch_sector_fund_flow_weekly(),
        "monthly": fetch_sector_fund_flow_monthly(),
    }
