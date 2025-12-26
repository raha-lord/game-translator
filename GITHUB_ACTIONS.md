# 🚀 GitHub Actions - Автоматическая сборка

Этот проект настроен для автоматической сборки Windows `.exe` файла через GitHub Actions.

## 📋 Что делает GitHub Actions?

При создании тега (например `v1.0`) автоматически:
1. ✅ Запускается Windows сервер на GitHub
2. ✅ Устанавливает Python и все зависимости
3. ✅ Собирает `.exe` через PyInstaller
4. ✅ Создаёт ZIP архив (~500-800 MB)
5. ✅ Публикует Release на GitHub
6. ✅ Прикрепляет готовый `.exe` к Release

**Всё автоматически! Бесплатно!** 🎉

## 🎯 Как создать Release

### Шаг 1: Закоммитьте изменения

```bash
cd /home/adam/www/game_transleter

# Инициализировать Git (если ещё не сделано)
git init

# Добавить все файлы
git add .

# Создать коммит
git commit -m "Initial commit - Game Translator MVP"
```

### Шаг 2: Создайте репозиторий на GitHub

1. Зайдите на [github.com](https://github.com)
2. Нажмите **"New repository"**
3. Назовите: `game-translator`
4. **Public** или **Private** (на ваш выбор)
5. Нажмите **"Create repository"**

### Шаг 3: Отправьте код на GitHub

```bash
# Добавить remote
git remote add origin https://github.com/ВАШ_USERNAME/game-translator.git

# Отправить код
git branch -M main
git push -u origin main
```

### Шаг 4: Создайте тег для сборки

```bash
# Создать тег версии
git tag v1.0.0

# Отправить тег на GitHub
git push origin v1.0.0
```

**Готово!** GitHub Actions автоматически запустится.

### Шаг 5: Проверьте сборку

1. Зайдите в репозиторий на GitHub
2. Перейдите во вкладку **"Actions"**
3. Увидите запущенный workflow **"Build and Release"**
4. Дождитесь завершения (~10-20 минут)

### Шаг 6: Скачайте готовый .exe

1. Перейдите во вкладку **"Releases"**
2. Найдите **v1.0.0**
3. Скачайте **GameTranslator-Windows.zip**
4. Готово! 🎉

## 🔄 Альтернатива: Ручной запуск

Можно запустить сборку вручную (без тега):

1. Зайдите в **Actions**
2. Выберите **"Build and Release"**
3. Нажмите **"Run workflow"**
4. Выберите ветку (обычно `main`)
5. Нажмите зелёную кнопку **"Run workflow"**

**Результат:** Артефакт появится в разделе Artifacts (доступен 90 дней)

## 📦 Что включено в Release

```
GameTranslator-Windows.zip (~500-800 MB)
└── GameTranslator/
    ├── GameTranslator.exe    ← Запускаемый файл
    ├── _internal/            ← Все библиотеки
    │   ├── paddleocr/
    │   ├── PyQt5/
    │   ├── opencv/
    │   └── ... (всё остальное)
    ├── README.md
    └── BUILD.md
```

## 🐛 Решение проблем

### Ошибка: "Build failed"

1. Перейдите в **Actions**
2. Кликните на failed workflow
3. Посмотрите логи - там будет точная ошибка
4. Исправьте код и создайте новый тег: `git tag v1.0.1 && git push origin v1.0.1`

### Ошибка: "Insufficient permissions"

В настройках репозитория:
1. **Settings** → **Actions** → **General**
2. Scroll до **Workflow permissions**
3. Выберите **"Read and write permissions"**
4. Сохраните

### Артефакт не создаётся

Проверьте что workflow запустился:
- **Actions** → должен быть workflow с галочкой ✅
- Если красный крестик ❌ - смотрите логи

### Сборка слишком долгая

Это нормально:
- Установка зависимостей: ~5-7 минут
- Сборка PyInstaller: ~5-10 минут
- Загрузка архива: ~2-3 минуты

**Итого:** 12-20 минут

## 📊 Версионирование

Используйте семантическое версионирование:

- **v1.0.0** - первый релиз
- **v1.1.0** - новая функциональность
- **v1.0.1** - исправление багов
- **v2.0.0** - крупные изменения

Примеры:
```bash
# Патч (баг-фикс)
git tag v1.0.1 && git push origin v1.0.1

# Минор (новая фича)
git tag v1.1.0 && git push origin v1.1.0

# Мажор (breaking changes)
git tag v2.0.0 && git push origin v2.0.0
```

## 🎯 Best Practices

### 1. Тестируйте перед релизом

```bash
# Запустите тесты
python tests/test_translator.py

# Если всё OK - создавайте тег
git tag v1.0.0
```

### 2. Описывайте изменения

При создании тега:
```bash
git tag -a v1.0.0 -m "Release v1.0.0 - MVP version

- Added screen capture
- Added OCR with PaddleOCR
- Added translation to Russian
- Added JSON export with coordinates
"
git push origin v1.0.0
```

### 3. Создавайте changelog

Создайте файл `CHANGELOG.md`:
```markdown
# Changelog

## [1.0.0] - 2024-12-26
### Added
- Screen capture module
- OCR recognition (PaddleOCR)
- Translation (Google Translate)
- JSON export with text coordinates
- Translation cache
```

## 🚀 Расширенные возможности

### Сборка для нескольких платформ

Можно добавить macOS и Linux:

```yaml
jobs:
  build:
    strategy:
      matrix:
        os: [windows-latest, ubuntu-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    # ... остальная конфигурация
```

### Автоматическое обновление

Можно настроить проверку обновлений в приложении:
```python
import requests

def check_updates():
    response = requests.get("https://api.github.com/repos/USER/REPO/releases/latest")
    latest_version = response.json()["tag_name"]
    # Сравнить с текущей версией
```

## 📞 Поддержка

Если возникли проблемы:
- Проверьте вкладку **Actions** на GitHub
- Посмотрите логи failed workflow
- Откройте Issue в репозитории
