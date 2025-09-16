import sqlite3
import logging

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Константа с именем файла базы данных
DB_NAME = 'url_shortener.db'


def create_connection():
    """Создает соединение с базой данных SQLite"""
    conn = None
    try:
        conn = sqlite3.connect(DB_NAME)
        logger.info("Подключение к SQLite успешно установлено")
    except sqlite3.Error as e:
        logger.error(f"Ошибка подключения к SQLite: {e}")
    return conn


def create_table():
    """Создает таблицу для хранения ссылок, если она не существует"""
    sql_create_links_table = """
    CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        short_code TEXT NOT NULL UNIQUE,
        original_url TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        click_count INTEGER DEFAULT 0
    );
    """

    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute(sql_create_links_table)
            conn.commit()
            logger.info("Таблица 'links' создана или уже существует")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при создании таблицы: {e}")
        finally:
            conn.close()
    else:
        logger.error("Не удалось создать соединение с базой данных для создания таблицы")


def add_link(short_code, original_url):
    """Добавляет новую ссылку в базу данных"""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO links (short_code, original_url) VALUES (?, ?)",
                (short_code, original_url)
            )
            conn.commit()
            logger.info(f"Ссылка добавлена: {short_code} -> {original_url}")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Короткий код '{short_code}' уже существует")
            return False
        except sqlite3.Error as e:
            logger.error(f"Ошибка при добавлении ссылки: {e}")
            return False
        finally:
            conn.close()
    return False


def get_original_url(short_code):
    """Возвращает оригинальную ссылку по короткому коду и увеличивает счетчик кликов"""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            # 1. Находим оригинальную ссылку
            cursor.execute(
                "SELECT original_url FROM links WHERE short_code = ?",
                (short_code,)
            )
            result = cursor.fetchone()

            if result:
                original_url = result[0]
                # 2. Увеличиваем счетчик кликов
                cursor.execute(
                    "UPDATE links SET click_count = click_count + 1 WHERE short_code = ?",
                    (short_code,)
                )
                conn.commit()
                logger.info(f"Найдена ссылка: {short_code} -> {original_url}")
                return original_url
            else:
                logger.warning(f"Ссылка с кодом '{short_code}' не найдена")
                return None
        except sqlite3.Error as e:
            logger.error(f"Ошибка при поиске ссылки: {e}")
            return None
        finally:
            conn.close()
    return None

# Вызываем функцию создания таблицы при импорте этого модуля
if __name__ == "__main__":
    create_table()