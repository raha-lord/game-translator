# 🔨 Инструкция по сборке Game Translator

Эта инструкция показывает как собрать проект в standalone `.exe` приложение для Windows.

## 📋 Требования

- **Windows 10/11**
- **Python 3.10+** (скачать с [python.org](https://www.python.org/downloads/))
- **5-10 GB свободного места** (для зависимостей и сборки)
- **Интернет** (для скачивания библиотек)

## 🚀 Быстрый старт (автоматическая сборка)

### Вариант 1: Автоматический скрипт (РЕКОМЕНДУЕТСЯ)

1. Скопируйте папку проекта на Windows
2. Откройте папку в проводнике
3. **Дважды кликните** на файл `build.bat`
4. Дождитесь завершения сборки (10-20 минут)
5. Готово! Приложение в папке `dist/GameTranslator/`

### Вариант 2: Ручная сборка

#### Шаг 1: Копирование проекта

Из WSL в Windows:
```bash
cp -r /home/adam/www/game_transleter /mnt/c/Users/YourName/game_translator
```

Или используйте Git/проводник.

#### Шаг 2: Откройте PowerShell/CMD в папке проекта

```cmd
cd C:\Users\YourName\game_translator
```

#### Шаг 3: Создайте виртуальное окружение

```cmd
python -m venv venv
venv\Scripts\activate
```

#### Шаг 4: Установите зависимости

```cmd
pip install -r requirements.txt
```

**Время установки:** 5-10 минут (PaddlePaddle ~190MB)

#### Шаг 5: Соберите приложение

```cmd
pyinstaller game_translator.spec --clean
```

**Время сборки:** 5-10 минут

#### Шаг 6: Проверьте результат

```cmd
dir dist\GameTranslator
```

Вы должны увидеть:
- `GameTranslator.exe` - главный исполняемый файл
- Множество `.dll` и `.pyd` файлов (зависимости)

## 📦 Результат сборки

После успешной сборки:

```
dist/
└── GameTranslator/
    ├── GameTranslator.exe    ← Главный файл
    ├── _internal/            ← Библиотеки и зависимости
    ├── config.py
    └── ... другие файлы
```

### Размер сборки

**Ожидаемый размер:** ~500-800 MB

Это много, но включает:
- PaddleOCR модели (~100MB)
- PaddlePaddle библиотека (~200MB)
- PyQt5 (~80MB)
- OpenCV (~50MB)
- Все остальные зависимости

### Распространение

**Вариант A: Папка целиком**
- Скопируйте всю папку `dist/GameTranslator/`
- Запустите `GameTranslator.exe`
- ✅ Работает на любом Windows без Python

**Вариант B: One-file сборка (опционально)**

Если нужен один `.exe` файл:

1. Измените в `game_translator.spec`:
```python
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,      # ← добавить
    a.zipfiles,      # ← добавить
    a.datas,         # ← добавить
    [],
    name='GameTranslator',
    ...
    onefile=True,    # ← добавить
    ...
)

# Удалить секцию COLLECT
```

2. Пересобрать:
```cmd
pyinstaller game_translator.spec --clean
```

Результат: один файл `dist/GameTranslator.exe` (~600MB)

**⚠️ Внимание:** One-file сборка медленнее запускается (распаковывает во временную папку).

## 🐛 Решение проблем

### Ошибка: "Python не найден"

Установите Python с [python.org](https://www.python.org/downloads/)

При установке отметьте **"Add Python to PATH"**

### Ошибка: "pip не найден"

```cmd
python -m ensurepip --upgrade
python -m pip --version
```

### Ошибка при установке PaddlePaddle

Попробуйте установить напрямую:

```cmd
pip install paddlepaddle==3.2.2 -f https://www.paddlepaddle.org.cn/whl/windows/mkl/avx/stable.html
```

### Ошибка: "Missing module XXX" при запуске .exe

Добавьте модуль в `game_translator.spec`:

```python
hidden_imports = [
    'paddleocr',
    'missing_module',  # ← добавьте сюда
]
```

Пересоберите:
```cmd
pyinstaller game_translator.spec --clean
```

### Приложение запускается и сразу закрывается

1. Откройте `game_translator.spec`
2. Найдите `console=True` (должно быть True для отладки)
3. Пересоберите
4. Запустите через CMD чтобы увидеть ошибки:
```cmd
dist\GameTranslator\GameTranslator.exe
```

### Очень долгий запуск приложения

Это нормально для первого запуска (загружает OCR модели).

Последующие запуски должны быть быстрее.

### Сборка занимает слишком много места

Можно уменьшить размер:

1. Исключить debug символы (уже сделано: `strip=False`)
2. Использовать UPX компрессию (уже включено)
3. Удалить ненужные языки OCR (требует настройки PaddleOCR)

## 🎯 Проверка работоспособности

После сборки протестируйте:

```cmd
cd dist\GameTranslator
GameTranslator.exe
```

Приложение должно:
1. Создать папки `logs/` и `output/`
2. Вывести логи в консоль
3. Запуститься без ошибок

## 📊 Чеклист готовности к распространению

- [ ] Сборка успешно завершена
- [ ] `GameTranslator.exe` запускается
- [ ] Логи пишутся в `logs/app.log`
- [ ] Папки `output/` создаются
- [ ] Протестировано на чистой Windows (без Python)
- [ ] Размер сборки разумный (~500-800MB)
- [ ] Создан README для пользователей
- [ ] (Опционально) Добавлена иконка приложения
- [ ] (Опционально) Создан installer (NSIS/Inno Setup)

## 🚀 Дополнительные улучшения

### Добавить иконку

1. Создайте файл `icon.ico` (256x256)
2. Положите в корень проекта
3. В `game_translator.spec` измените:
```python
icon='icon.ico'
```

### Создать installer

Используйте **Inno Setup** или **NSIS** для создания `.exe` инсталлятора:

```
GameTranslatorSetup.exe
  ├── Установка в Program Files
  ├── Создание ярлыка на рабочем столе
  ├── Автозапуск при старте Windows
  └── Деинсталлятор
```

### Подписать приложение

Для избежания предупреждений Windows SmartScreen:

1. Получите Code Signing сертификат
2. Подпишите `.exe`:
```cmd
signtool sign /f certificate.pfx /p password /tr http://timestamp.digicert.com GameTranslator.exe
```

## 📞 Поддержка

Если возникли проблемы:
- Проверьте логи в `logs/app.log`
- Запустите через консоль чтобы увидеть ошибки
- Откройте Issue на GitHub
