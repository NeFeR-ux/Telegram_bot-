import requests
import json


class APIException(Exception):
    """Собственное исключение для ошибок API"""
    pass


class CryptoContext:
    @staticmethod
    def get_price(base: str, quote: str, amount: str):
        """
        Получает цену amount единиц валюты base в валюте quote
        """
        # Словарь для перевода русских названий в коды валют
        currencies = {
            'рубль': 'RUB',
            'доллар': 'USD',
            'евро': 'EUR'
        }

        # Проверяем, что валюты есть в словаре
        if base not in currencies:
            raise APIException(f'Валюта "{base}" не найдена. Доступные валюты: рубль, доллар, евро')

        if quote not in currencies:
            raise APIException(f'Валюта "{quote}" не найдена. Доступные валюты: рубль, доллар, евро')

        # Получаем коды валют
        base_code = currencies[base]
        quote_code = currencies[quote]

        try:
            # Пробуем преобразовать количество в число
            amount = float(amount.replace(',', '.'))
            if amount <= 0:
                raise APIException('Количество должно быть положительным числом')
        except ValueError:
            raise APIException(f'Не удалось обработать количество: "{amount}". Введите число')

        # Отправляем запрос к API
        try:
            # Используем бесплатное API exchangerate-api.com
            url = f"https://api.exchangerate-api.com/v4/latest/{base_code}"
            response = requests.get(url)

            # Проверяем успешность запроса
            if response.status_code != 200:
                raise APIException('Ошибка при получении курса валют. Попробуйте позже')

            # Парсим JSON ответ
            data = response.json()

            # Проверяем, есть ли нужная валюта в ответе
            if quote_code not in data['rates']:
                raise APIException(f'Не удалось получить курс для пары {base}/{quote}')

            # Получаем курс и вычисляем результат
            rate = data['rates'][quote_code]
            total = rate * amount

            return total

        except requests.exceptions.ConnectionError:
            raise APIException('Ошибка подключения. Проверьте интернет-соединение')
        except requests.exceptions.Timeout:
            raise APIException('Превышено время ожидания ответа от сервера')
        except json.JSONDecodeError:
            raise APIException('Ошибка при обработке ответа от сервера')
        except KeyError:
            raise APIException('Неожиданный формат ответа от сервера')
        except Exception as e:
            raise APIException(f'Неизвестная ошибка: {str(e)}')