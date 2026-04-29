from datetime import date
import requests
from utils.config import NEWS_API_KEY, NEWSAPI_URL

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _get_session():
    s = requests.Session()
    s.trust_env = False
    return s


def fetch_newsapi(category: str = "general", page_size: int = 10) -> list[dict]:
    if not NEWS_API_KEY:
        print("[NewsCollector] NEWS_API_KEY not set, skipping NewsAPI")
        return []
    try:
        params = {
            "apiKey": NEWS_API_KEY,
            "category": category,
            "pageSize": page_size,
            "language": "en",
        }
        resp = _get_session().get(f"{NEWSAPI_URL}/top-headlines", params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("articles", [])
        return [
            {
                "title": art.get("title", ""),
                "source": art.get("source", {}).get("name", ""),
                "url": art.get("url", ""),
                "heat_score": 100 - i * 5,
            }
            for i, art in enumerate(articles)
        ]
    except Exception as e:
        print(f"[NewsCollector] NewsAPI error: {e}")
        return []


def fetch_cn_news() -> list[dict]:
    try:
        url = "https://np-listapi.eastmoney.com/comm/web/getNewsList"
        params = {"client": "web", "bizid": "1", "needInteractData": "0", "page_size": "10"}
        resp = _get_session().get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("data", {}).get("list", [])
        return [
            {
                "title": art.get("title", ""),
                "source": art.get("source", ""),
                "url": art.get("url", ""),
                "heat_score": 100 - i * 5,
            }
            for i, art in enumerate(articles[:10])
        ]
    except Exception as e:
        print(f"[NewsCollector] CN news error: {e}")
        return []


def build_news_ranking(articles: list[dict], period: str, category: str) -> list[dict]:
    today = date.today().isoformat()
    return [
        {
            "date": today,
            "period": period,
            "rank": i + 1,
            "title": art.get("title", ""),
            "source": art.get("source", ""),
            "url": art.get("url", ""),
            "category": category,
            "heat_score": art.get("heat_score", 0),
        }
        for i, art in enumerate(articles[:10])
    ]


def collect_all_news():
    international = fetch_newsapi("general", 10)
    domestic = fetch_cn_news()
    combined = international[:5] + domestic[:5]

    return {
        "daily": build_news_ranking(combined, "daily", "mixed"),
        "weekly": build_news_ranking(combined, "weekly", "mixed"),
        "monthly": build_news_ranking(combined, "monthly", "mixed"),
    }
