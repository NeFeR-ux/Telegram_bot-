import telebot
from config import TOKEN
from extensions import APIException, CryptoContext

# Инициализация бота
bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=['start', 'help'])
def send_instructions(message):
    """Обработчик команд /start и /help"""
    text = (
        "Бот для конвертации валют\n\n"
        "Инструкция по использованию:\n"
        "Отправьте сообщение в формате:\n"
        "<имя валюты> <валюта, в которой узнать цену> <количество>\n\n"
        "Примеры:\n"
        "доллар рубль 100\n"
        "евро доллар 10\n"
        "рубль евро 500\n\n"
        "Доступные команды:\n"
        "/values — список доступных валют\n"
        "/help — показать инструкцию\n"
        "/start — начать работу"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=['values'])
def show_currencies(message):
    """Обработчик команды /values - показывает доступные валюты"""
    text = (
        "Доступные валюты:\n\n"
        "рубль\n"
        "доллар\n"
        "евро\n\n"
        "Пример: доллар рубль 100"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(content_types=['text'])
def convert_currency(message):
    """Основной обработчик - конвертирует валюту"""
    try:
        # Разбиваем сообщение на части
        parts = message.text.lower().split()

        # Проверяем количество частей
        if len(parts) != 3:
            raise APIException(
                'Неверный формат сообщения!\n\n'
                'Нужно отправить: <валюта> <валюта> <количество>\n'
                'Пример: доллар рубль 100'
            )

        base, quote, amount = parts

        # Проверка на одинаковые валюты
        if base == quote:
            raise APIException('Указаны одинаковые валюты. Конвертация не имеет смысла')

        # Получаем результат конвертации
        total = CryptoContext.get_price(base, quote, amount)

        # Формируем ответ
        result = f"{amount} {base} = {total:.2f} {quote}"

        bot.send_message(message.chat.id, result)

    except APIException as e:
        # Отправляем пользователю понятную ошибку
        bot.send_message(message.chat.id, str(e))
    except Exception as e:
        # Ловим все остальные ошибки
        error_text = f"Системная ошибка: {type(e).__name__}: {str(e)}"
        bot.send_message(message.chat.id, error_text)

        # Для отладки выводим в консоль
        print(f"Ошибка: {type(e).__name__} - {e}")


if __name__ == '__main__':
    print('Бот запущен и готов к работе...')
    print('Нажмите Ctrl+C для остановки')
    try:
        bot.polling(none_stop=True)
    except KeyboardInterrupt:
        print('\nБот остановлен')
    except Exception as e:
        print(f'Критическая ошибка: {e}')