import requests
from datetime import date

API_URL = "https://web.ifzq.gtimg.cn/appstock/app/board/index"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _get_session():
    s = requests.Session()
    s.trust_env = False
    return s


def _fetch_all_boards() -> list[dict]:
    """Fetch all board categories and merge into single list."""
    session = _get_session()
    try:
        resp = session.get(API_URL, params={"p": 1, "s": 100, "o": 0}, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            print(f"[StockCollector] API error code: {data.get('code')}")
            return []
        fundflow = data.get("data", {}).get("fundflow", {})
        all_boards = []
        seen = set()
        for category in ("plate", "concept", "area"):
            cat_data = fundflow.get(category, {})
            for sub_key in ("top", "top_d5", "top_d20"):
                for board in cat_data.get(sub_key, []):
                    name = board.get("name", "")
                    if name and name not in seen:
                        seen.add(name)
                        all_boards.append(board)
        return all_boards
    except Exception as e:
        print(f"[StockCollector] fetch error: {e}")
        return []


def fetch_sector_fund_flow_daily() -> list[dict]:
    try:
        boards = _fetch_all_boards()
        if not boards:
            return []
        boards.sort(key=lambda x: float(x.get("zljlr", 0)), reverse=True)
        today = date.today().isoformat()
        return [
            {
                "date": today,
                "period": "daily",
                "rank": i + 1,
                "sector_name": b.get("name", ""),
                "net_inflow": float(b.get("zljlr", 0)) / 1e4,
                "inflow": float(b.get("zllr", 0)) / 1e4,
                "outflow": float(b.get("zllc", 0)) / 1e4,
            }
            for i, b in enumerate(boards[:10])
        ]
    except Exception as e:
        print(f"[StockCollector] daily error: {e}")
        return []


def fetch_sector_fund_flow_weekly() -> list[dict]:
    try:
        boards = _fetch_all_boards()
        if not boards:
            return []
        boards.sort(key=lambda x: float(x.get("zljlr_d5", 0)), reverse=True)
        today = date.today().isoformat()
        return [
            {
                "date": today,
                "period": "weekly",
                "rank": i + 1,
                "sector_name": b.get("name", ""),
                "net_inflow": float(b.get("zljlr_d5", 0)) / 1e4,
                "inflow": float(b.get("zllr", 0)) / 1e4,
                "outflow": float(b.get("zllc", 0)) / 1e4,
            }
            for i, b in enumerate(boards[:10])
        ]
    except Exception as e:
        print(f"[StockCollector] weekly error: {e}")
        return []


def fetch_sector_fund_flow_monthly() -> list[dict]:
    try:
        boards = _fetch_all_boards()
        if not boards:
            return []
        boards.sort(key=lambda x: float(x.get("zljlr_d20", 0)), reverse=True)
        today = date.today().isoformat()
        return [
            {
                "date": today,
                "period": "monthly",
                "rank": i + 1,
                "sector_name": b.get("name", ""),
                "net_inflow": float(b.get("zljlr_d20", 0)) / 1e4,
                "inflow": float(b.get("zllr", 0)) / 1e4,
                "outflow": float(b.get("zllc", 0)) / 1e4,
            }
            for i, b in enumerate(boards[:10])
        ]
    except Exception as e:
        print(f"[StockCollector] monthly error: {e}")
        return []


def collect_all_stock_data():
    return {
        "daily": fetch_sector_fund_flow_daily(),
        "weekly": fetch_sector_fund_flow_weekly(),
        "monthly": fetch_sector_fund_flow_monthly(),
    }
