from data.stock_collector import collect_all_stock_data
from data.news_collector import collect_all_news
from data.database import save_stock_rankings, save_news_rankings, get_latest_update_time


def refresh_all_data():
    success = 0
    errors = []

    try:
        stock_data = collect_all_stock_data()
        for period, rankings in stock_data.items():
            if rankings:
                save_stock_rankings(rankings)
        success += 1
    except Exception as e:
        errors.append(f"Stock: {e}")

    try:
        news_data = collect_all_news()
        for period, rankings in news_data.items():
            if rankings:
                save_news_rankings(rankings)
        success += 1
    except Exception as e:
        errors.append(f"News: {e}")

    return success, errors


def get_last_update():
    return get_latest_update_time()
