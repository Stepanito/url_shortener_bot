from flask import Flask, redirect, request, render_template
import logging
from database import add_link, get_original_url  # Импортируем функцию для поиска ссылки в БД

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создаем Flask приложение
app = Flask(__name__)


# Маршрут для перенаправления с короткой ссылки на оригинальную
@app.route('/<short_code>')
def redirect_to_original(short_code):
    """Перенаправляет пользователя с короткого кода на оригинальный URL"""
    logger.info(f"Получен запрос для короткого кода: '{short_code}'")

    # Ищем оригинальную ссылку в базе данных
    original_url = get_original_url(short_code)

    if original_url:
        logger.info(f"Перенаправляю на: {original_url}")
        return redirect(original_url)
    else:
        logger.warning(f"Короткий код '{short_code}' не найден в базе данных")
        return "Ссылка не найдена", 404


# Новый маршрут для платной формы
@app.route('/payment', methods=['GET', 'POST'])
def payment_form():
    """Обрабатывает форму оплаты красивого short code"""
    if request.method == 'POST':
        # Получаем данные из формы
        custom_code = request.form.get('custom_code')
        card_number = request.form.get('card_number')  # В реальном проекте так делать нельзя!

        logger.info(f"Попытка оплаты для кода: '{custom_code}' с карты: {card_number}")

        # Простая "валидация" карты (имитация)
        if card_number.replace(" ", "") == "4242424242424242":
            # Пытаемся сохранить код (пока без привязки к пользователю)
            success = add_link(custom_code, "https://example.com")  # Заглушка URL

            if success:
                message = f"✅ Оплата прошла успешно! Ваш short code: '{custom_code}'"
                return render_template('payment.html', message=message, success=True)
            else:
                message = "❌ Этот short code уже занят. Попробуйте другой."
                return render_template('payment.html', message=message, success=False)
        else:
            message = "❌ Ошибка оплаты. Проверьте данные карты."
            return render_template('payment.html', message=message, success=False)

    # Если GET-запрос, просто показываем форму
    return render_template('payment.html')


# Запускаем сервер
# if __name__ == '__main__':
#    app.run(debug=True, host='0.0.0.0', port=5000)