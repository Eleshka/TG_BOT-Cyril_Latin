import logging
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters.command import Command
import datetime
import os

# Objects
bot = Bot(token='8517054889:AAG6vqSDREdK1UXRKTziJhdGe-Ou_XZSlh4')
dp = Dispatcher()

# Настройка логирования в файл
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "bot.log")

# Создаем папку для логов если её нет
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Настройка формата логов
log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# Время создания лога, имя логгера, уровень важности (DEBAG, INFO, WARNING, ERROR, CRITICAL), текст сообщения

# Настройка обработчиков
logging.basicConfig(
    level=logging.INFO,#обрабатываются сообщения выше уровня INFO (DEBAG игнорируются)
    format=log_format,
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),  # Логи в файл
        logging.StreamHandler()  # Логи в консоль 
    ]
)

logger = logging.getLogger('Cyr_Lat')

# Таблица транслитерации согласно приказу МИД России
TRANSLIT_TABLE = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'i', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
    'ъ': 'ie', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'iu', 'я': 'ia',
    'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'E',
    'Ж': 'Zh', 'З': 'Z', 'И': 'I', 'Й': 'I', 'К': 'K', 'Л': 'L', 'М': 'M',
    'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
    'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch',
    'Ъ': 'Ie', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Iu', 'Я': 'Ia'
}

def transliterate_russian_to_latin(text: str) -> str:
    """Транслитерирует русский текст в латиницу с заглавной буквой для каждого слова"""
    # Разбиваем текст на слова
    words = text.split()
    translit_words = []
    
    for word in words:
        # Транслитерируем всё слово в нижнем регистре
        translit_word_lower = ''.join(TRANSLIT_TABLE.get(char.lower(), char.lower()) for char in word)
        # Делаем первую букву заглавной, остальные оставляем как есть (уже в нижнем регистре)
        translit_word = translit_word_lower[0].upper() + translit_word_lower[1:]
        translit_words.append(translit_word)
    
    return ' '.join(translit_words)

# Start command
@dp.message(Command(commands=['start']))
async def proccess_command_start(message: Message):
    user_name = message.from_user.full_name
    user_id = message.from_user.id
    text = f"Привет, {user_name}!\nОтправь мне ФИО по-русски и я напишу их латиницей согласно правилам МИД РФ."
    
    # Логирование старта бота
    logger.info(f"START: {user_name} (ID: {user_id}) запустил бота")
    
    await bot.send_message(chat_id=user_id, text=text)

# Processing of all messages - транслитерация русских имен и фамилий
@dp.message()
async def send_latin(message: Message):
    user_name = message.from_user.full_name
    user_id = message.from_user.id
    text = message.text
    
    # Логирование входящего сообщения
    logger.info(f"INCOMING: {user_name} (ID: {user_id}) отправил: '{text}'")
    
    # Транслитерируем текст
    transliterated_text = transliterate_russian_to_latin(text)
    
    # Логирование результата транслитерации
    logger.info(f"TRANSLITERATION: '{text}' -> '{transliterated_text}' для пользователя {user_name}")
    
    # Отправляем результат транслитерации
    response = f"{transliterated_text}"
    await message.answer(text=response)

# Обработка ошибок
@dp.errors()
async def error_handler(update, exception):
    logger.error(f"ERROR: {exception} в update: {update}")

# Initialize pulling
if __name__ == '__main__':
    logger.info("=== Бот запущен ===")
    try:
        dp.run_polling(bot)
    except Exception as e:
        logger.error(f"CRITICAL ERROR: {e}")
    finally:
        logger.info("=== Бот остановлен ===")