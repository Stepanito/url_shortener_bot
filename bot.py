import sqlite3
import logging
import secrets
import string
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from database import add_link, get_original_url  # Импортируем наши функции из database.py

# Настройка логирования чтобы видеть что происходит
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Функция для генерации случайного короткого кода
def generate_short_code(length=6):
    """Генерирует случайный короткий код из букв и цифр"""
    alphabet = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
    return ''.join(secrets.choice(alphabet) for _ in range(length))

# Создаем функцию-обработчик команды /start
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет сообщение когда вызвана команда /start"""
    user = update.effective_user
    await update.message.reply_html(
        f"Привет, {user.mention_html()}! 👋\nЯ бот для сокращения ссылок. Отправь мне длинную ссылку, и я дам тебе короткую."
    )

# Создаем функцию-обработчик команды /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет сообщение когда вызвана команда /help"""
    help_text = """
Вот что я умею:
/start - Начать работу с ботом
/help - Показать справку
/shorten <ссылка> - Сократить ссылку (бесплатно, случайный код)
/premium - Купить красивый short code (100 ₽)
/stats - Показать статистику (скоро!)
    """
    await update.message.reply_text(help_text)


# Обработчик команды /shorten
async def shorten_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сокращает длинную ссылку"""
    # Проверяем, что пользователь указал ссылку после команды
    if not context.args:
        await update.message.reply_text(
            "Пожалуйста, укажите ссылку для сокращения после команды.\n"
            "Например: /shorten https://example.com/very-long-url"
        )
        return

    original_url = context.args[0]

    # Простая проверка на валидность URL (можно улучшить)
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url

    # Генерируем короткий код
    short_code = generate_short_code()

    # Пытаемся сохранить в базу данных
    success = add_link(short_code, original_url)

    if success:
        # Формируем информативное сообщение
        message = (
            f"✅ Ссылка успешно сокращена!\n\n"
            f"• Оригинальная ссылка: {original_url}\n"
            f"• Короткий код: {short_code}\n"
            f"• Для перехода: http://localhost:5000/{short_code}\n\n"
            f"Скоро мы заменим localhost на настоящий домен!"
        )
        await update.message.reply_text(message)
    else:
        await update.message.reply_text(
            "Произошла ошибка при сохранении ссылки. "
            "Попробуйте еще раз или обратитесь к администратору."
        )


# Обработчик команды /premium
async def premium_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Предлагает купить красивый short code"""
    payment_url = "http://localhost:5000/payment"  # Пока localhost, потом заменим на реальный домен

    message = (
        "🎁 Хотите красивый и запоминающийся short code вместо случайного?\n\n"
        "Например: 'my_business' вместо 'aB3dEf'\n\n"
        f"Перейдите по ссылке и оплатите всего 100 ₽: {payment_url}"
    )

    await update.message.reply_text(message)

def main():
    """Запускаем бота"""
    # Создаем Application и передаем ему токен бота
    application = Application.builder().token("8256825485:AAHvaYcQPiP5X6xVnNAIYt6GRQkp353o-vQ").build()

    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("shorten", shorten_command))
    application.add_handler(CommandHandler("premium", premium_command))

    # Запускаем бота в режиме опроса (polling)
    application.run_polling()

if __name__ == "__main__":
    main()