import requests


SUPPORTED = ["USD", "EUR", "RUB"]
URL = "https://open.er-api.com/v6/latest/"


def convert(amount, base, target):
    try:
        r = requests.get(URL + base, timeout=5)
        data = r.json()

        if "rates" not in data or target not in data["rates"]:
            raise ValueError("Не удалось получить курс.")

        rate = data["rates"][target]
        return amount * rate

    except Exception as e:
        raise ValueError(f"Ошибка при получении данных: {e}")



