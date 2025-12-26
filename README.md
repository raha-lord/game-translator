# Game Translator

Автоматический переводчик текста из игр в реальном времени.

## 🎮 Возможности

- **Захват экрана** по горячей клавише (F9)
- **OCR распознавание** всех текстов с координатами (PaddleOCR)
- **Перевод** на русский язык (Google Translate)
- **Сохранение результатов** в JSON с координатами для будущего оверлея
- **Кэширование** переводов для мгновенных повторных запросов
- **Фильтрация** UI элементов и ненужного текста
- **GUI интерфейс** на PyQt5 (в разработке)

## 📋 Требования

- **Python 3.10+**
- **Windows 10/11** (для финального использования)
- Интернет соединение (для перевода)
- Права администратора (для глобальных горячих клавиш)

## 🚀 Использование

### Вариант A: Готовое приложение (.exe)

**Самый простой способ!** Просто скачайте собранное приложение:

1. Скачайте `GameTranslator.zip` из [Releases](../../releases)
2. Распакуйте архив
3. Запустите `GameTranslator.exe`
4. Готово! Python не требуется ✅

### Вариант B: Сборка из исходников

#### 1. Клонировать репозиторий

```bash
cd /path/to/project
```

#### 2. Создать виртуальное окружение (рекомендуется)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/WSL
source venv/bin/activate
```

#### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

**Примечание:** Первый запуск OCR загрузит модели PaddleOCR (~100MB).

### Вариант C: Компиляция в .exe

Для создания standalone приложения см. **[BUILD.md](BUILD.md)**

**Быстрый старт:**
```cmd
# На Windows
build.bat
```

Результат: `dist/GameTranslator/GameTranslator.exe` (~500-800 MB)

## 📦 Структура проекта

```
game_translator/
├── main.py                 # Точка входа
├── config.py              # Конфигурация
├── requirements.txt       # Зависимости
│
├── core/                  # Основные модули
│   ├── screen_capture.py  # Захват экрана
│   ├── ocr_engine.py      # OCR распознавание
│   ├── translator.py      # Перевод текста
│   ├── cache.py           # Кэширование
│   └── file_saver.py      # Сохранение в JSON/CSV
│
├── gui/                   # GUI (в разработке)
│   ├── main_window.py
│   └── result_window.py
│
├── utils/                 # Утилиты
│   ├── logger.py          # Логирование
│   └── hotkeys.py         # Горячие клавиши (TODO)
│
├── tests/                 # Тесты
│   ├── test_screen_capture.py
│   ├── test_ocr.py
│   └── test_translator.py
│
├── output/               # Результаты
│   └── translations/     # JSON файлы
│
└── logs/                 # Логи
    └── app.log
```

## 🧪 Тестирование модулей

### Тест захвата экрана

```bash
python tests/test_screen_capture.py
```

Проверяет:
- Захват полного экрана
- Ресайз изображений
- Масштабирование координат
- Сохранение скриншотов

### Тест OCR

```bash
python tests/test_ocr.py
```

Проверяет:
- Распознавание текста (PaddleOCR)
- Фильтрацию текстов
- Приоритизацию
- Предобработку изображений

**Важно:** Первый запуск загрузит модели OCR!

### Тест перевода

```bash
python tests/test_translator.py
```

Проверяет:
- Перевод текстов (Google Translate)
- Обработку ошибок
- Определение языка
- Retry logic

**Важно:** Требует интернет!

## 🛠️ Конфигурация

Настройки в `config.py`:

```python
# Горячие клавиши
DEFAULT_HOTKEY = 'F9'

# OCR
OCR_LANGUAGE = 'en'
OCR_CONFIDENCE_THRESHOLD = 0.6

# Перевод
TRANSLATION_SOURCE = 'en'
TRANSLATION_TARGET = 'ru'

# Фильтрация
MIN_TEXT_LENGTH = 3
MIN_CONFIDENCE = 0.6

# Производительность
SCREEN_RESIZE_MODE = 'normal'  # 'fast', 'normal', 'quality'
CACHE_SIZE = 1000
```

## 📊 Формат JSON результатов

Каждый перевод сохраняется в `output/translations/translation_YYYY-MM-DD_HH-MM-SS.json`:

```json
{
  "timestamp": "2024-12-26T15:30:45",
  "screen_resolution": {"width": 1920, "height": 1080},
  "scale_factor": 1.0,
  "detected_texts": [
    {
      "id": 1,
      "original": "Mission: Destroy the enemy base",
      "translation": "Миссия: Уничтожить вражескую базу",
      "bbox": {"x": 100, "y": 50, "width": 800, "height": 60},
      "confidence": 0.95,
      "from_cache": false,
      "priority": 10
    }
  ],
  "total_texts_found": 15,
  "total_texts_filtered": 8,
  "total_texts_translated": 8,
  "processing_time_ms": 1250
}
```

### Координаты для оверлея

Поле `bbox` содержит координаты в пикселях:
- `x, y` - левый верхний угол
- `width, height` - размер блока текста

Эти координаты можно использовать для отображения перевода поверх игры.

## 🔧 Текущий статус разработки

### ✅ Готово (MVP Core)

- [x] Базовая структура проекта
- [x] Модуль захвата экрана (ScreenCapture)
- [x] Модуль OCR (OCREngine с PaddleOCR)
- [x] Модуль перевода (Translator)
- [x] Модуль сохранения (FileSaver - JSON/CSV)
- [x] Кэширование (TranslationCache - LRU)
- [x] Логирование (Logger)
- [x] Конфигурация (config.py)
- [x] Тесты для всех модулей

### 🚧 В разработке

- [ ] GUI интерфейс (PyQt5)
  - [ ] Главное окно (MainWindow)
  - [ ] Окно результатов (ResultWindow)
- [ ] Модуль горячих клавиш (HotkeyManager)
- [ ] Интеграция компонентов (TranslatorCore)
- [ ] Финальное тестирование на Windows

### 📅 Будущее

- [ ] Оверлей поверх игр (v1.1)
- [ ] Умная категоризация текстов (миссии/диалоги/UI)
- [ ] Поддержка японского/китайского/корейского
- [ ] Словарь пользовательских терминов
- [ ] System tray интеграция
- [ ] Автоматический режим

## 🐛 Известные ограничения

- **WSL2:** Разработка ведется в WSL2, финальное тестирование на Windows
- **Полноэкранные игры:** Требуется borderless fullscreen режим
- **Античиты:** Могут блокировать оверлеи (в будущих версиях)
- **Точность OCR:** Зависит от шрифта и качества изображения
- **Перевод:** Качество зависит от Google Translate API

## 📝 Логи

Логи сохраняются в `logs/app.log` с ротацией:
- Максимальный размер: 10MB
- Количество бэкапов: 5
- Формат: `[TIMESTAMP] [LEVEL] [MODULE] - MESSAGE`

Уровни логирования: `DEBUG`, `INFO`, `WARNING`, `ERROR`

## 📄 Лицензия

MIT License

## 👨‍💻 Разработка

Для продолжения разработки см. `doc/plan.md` - подробный план всех этапов.

### Следующие шаги:
1. Создать GUI интерфейс (PyQt5)
2. Интегрировать все модули
3. Добавить горячие клавиши
4. Протестировать на Windows с реальными играми
