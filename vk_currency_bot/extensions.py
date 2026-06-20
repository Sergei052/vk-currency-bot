import requests
import json

class APIException(Exception):
    pass
class CurrencyConverter:
    currencies = {
        "евро": "EUR",
        "доллар": "USD",
        "рубль": "RUB"
    }
    @staticmethod
    def get_price(base,quote,amount):
        base = base.lower()
        quote = quote.lower()



        if base == quote:
            raise APIException("Нельзя переводить одинаковые валюты")

        try:
            base_ticker = CurrencyConverter.currencies[base]
        except KeyError:
            raise APIException(f"Не удалось обработать валюту {base}")

        try:
            quote_ticker = CurrencyConverter.currencies[quote]
        except KeyError:
            raise APIException(f"Не удалось обработать валюту {quote}")
        try:
            amount = float(amount)
        except ValueError:
            raise APIException(f"Не удалось обработать количество {amount}")

        try:
            url = f"https://v6.exchangerate-api.com/v6/d9f9d0b7930d91f0b5351917/latest/{base_ticker}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise APIException(f"Ошибка запроса к сервису курсов: {e}")


        try:
            data = response.json()
        except ValueError:
            snippet = response.text[:400].replace("\n", ' ')
            raise APIException(f"HTTP {response.status_code} тело {snippet}")

        rates = data.get("conversion_rates") or data.get("rates")
        if not isinstance(rates,dict):
            raise APIException(f"{str(data)[:300]}")
        rate = rates.get(quote_ticker)
        if rate is None:
            raise APIException(f"Курс для {quote_ticker} не найден. Примеры доступных: {', '.join(list(rates.keys())[:10])}")


        try:
            total = rate * amount
        except ValueError as e:
            raise APIException(f"Ошибка вычисления {e}")

        return total

