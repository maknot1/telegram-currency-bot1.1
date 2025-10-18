import requests
from config import API_KEY, URL_LISTINGS, URL_QUOTES



def get_top_cryptos():
    """Возвращает список топовых криптовалют"""
    parameters = {
        'start': '1',
        'limit': '20',
        'convert': 'USD'
    }
    headers = {
        'Accepts': 'application/json',
        'X-CMC_PRO_API_KEY': API_KEY,
    }

    r = requests.get(URL_LISTINGS, headers=headers, params=parameters)
    data = r.json()

    if "data" not in data:
        raise ValueError("Ошибка при получении данных с CoinMarketCap")

    crypto_list = []
    result_text = "📊 Топ криптовалют:\n\n"

    for coin in data["data"]:
        name = coin["name"]
        symbol = coin["symbol"]
        price = coin["quote"]["USD"]["price"]
        rank = coin["cmc_rank"]

        crypto_list.append(symbol)
        result_text += f"{rank}. {name} ({symbol}) — ${price:,.2f}\n"

    return result_text, crypto_list


def get_price(symbol_from, symbol_to):
    """Возвращает курс symbol_from к symbol_to"""
    headers = {"Accepts": "application/json", "X-CMC_PRO_API_KEY": API_KEY}
    params = {"symbol": symbol_from, "convert": symbol_to}

    try:
        r = requests.get(URL_QUOTES, headers=headers, params=params)
        data = r.json()
        price = data["data"][symbol_from][0]["quote"][symbol_to]["price"]
        return price
    except Exception as e:
        print("Ошибка при получении курса:", e)
        return None
