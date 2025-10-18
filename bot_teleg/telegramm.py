import telebot
import requests
import time
from config import TOKEN
from crypto import get_top_cryptos, get_price
from values import SUPPORTED, convert
from Exception import APIException


bot = telebot.TeleBot(TOKEN)


# --- Команда /start ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, f"Привет! \n\n чтобы увидеть список из топ 20 криптовалюты, введи: \n /crypto "
                          "  \n\n для просмотра доступных фиатных валют введи: \n /values \n\n "
                          "/calc_crypto для расчёта криптовалюты \n\n /calc_value для расчёта фиата")

# --- Команда /crypto ---
@bot.message_handler(commands=['crypto'])
def send_crypto(message):
    global crypto_list
    try:
        result_text, crypto_list = get_top_cryptos()
        bot.reply_to(message, result_text)
        print("🔥 Обновлённый список:", crypto_list)
    except Exception as e:
        bot.reply_to(message, f"Ошибка при получении данных: {e}")

# --- Команда /values ---
@bot.message_handler(commands=['values'])
def send_rates(message):
    base = "USD"
    try:
        r = requests.get(f"https://open.er-api.com/v6/latest/{base}", timeout=5)
        data = r.json()
        rates = data.get("rates", {})

        text = (
            "Доступны для конвертации: USD, RUB, EUR \n\n"
            f"📊 Курсы относительно 1 {base}:\n\n"
            f"🇪🇺 1 USD = {rates.get('EUR', '—'):.2f} EUR\n"
            f"🇷🇺 1 USD = {rates.get('RUB', '—'):.2f} RUB"
        )
        bot.send_message(message.chat.id, text)

    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при получении данных: {e}")


# --- Команда /calc_crypto ---
@bot.message_handler(commands=['calc_crypto'])
def send_calc_help(message):
    msg = (
        "💱 Поддерживаю только крипту из списка.\n"
        "💰 Чтобы узнать цену крипты в фиате:\n"
        "`BTC 2 USD`\n"
        "💱 Чтобы узнать цену фиата в крипте:\n"
        "`USD 1000 BTC`\n\n"
        "⚙️ Использовать можно только монеты из /crypto"
    )
    bot.send_message(message.chat.id, msg, parse_mode="Markdown")

# --- Команда /calc_value ---
@bot.message_handler(commands=['calc_value'])
def send_welcome(message):
    text = (
        "💱 Поддерживаю только: USD, EUR, RUB.\n"
        "Чтобы конвертировать, введи:\n"
        "`USD 100 EUR` — из долларов в евро\n"
        "`RUB 500 USD` — из рублей в доллары\n\n"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

# --- Обработчик потенциальных ошибок ---
@bot.message_handler(func=lambda msg: True)
def handle_message(message):
    global crypto_list

    try:
        parts = message.text.upper().split()

        if len(parts) != 3:
            raise APIException("⚠ Формат неверен. Пример: `BTC 2 USD` или `USD 100 EUR`")

        base, amount, target = parts

        try:
            amount = float(amount)
        except ValueError:
            raise APIException("❗ Количество должно быть числом.")

        # --- Проверяем, крипта ли это ---
        if base in crypto_list or target in crypto_list:
            price = get_price(base, target)
            if price:
                result = amount * price
                bot.reply_to(message, f"💰 {amount} {base} = {result:,.2f} {target}")
                return

            price = get_price(target, base)
            if price:
                result = amount / price
                bot.reply_to(message, f"💰 {amount} {base} = {result:.6f} {target}")
                return

            raise APIException("❌ Не удалось рассчитать крипту. Проверь тикеры или обнови /crypto.")

        # --- Если обе валюты фиатные ---
        if base not in SUPPORTED or target not in SUPPORTED:
            raise APIException(f"🚫 Валюта {base} или {target} не поддерживается.")

        result = convert(amount, base, target)
        bot.reply_to(message, f"💰 {amount:,.2f} {base} = {result:,.2f} {target}")

    except APIException as e:
        bot.reply_to(message, e.message)

    except Exception as e:
        bot.reply_to(message, f"⚠ Неожиданная ошибка: {type(e).__name__} — {e}")


if __name__ == "__main__":
    bot.polling(none_stop=True)

while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=5)
        except Exception as e:
            print("⚠️ Error:", e)
            time.sleep(5)