# 🚀 GPU Acceleration Setup (NVIDIA Only)

## Зачем нужно GPU?

- **OCR на CPU**: ~18000ms (18 секунд)
- **OCR на GPU**: ~2000-4000ms (2-4 секунды)
- **Ускорение**: в 4-9 раз быстрее!

---

## ✅ Требования

1. **Видеокарта NVIDIA** (GeForce GTX 900+, RTX серия)
2. **Windows с драйверами NVIDIA**
3. **Python 3.11**

---

## 🔍 Шаг 1: Проверка наличия GPU

Откройте **PowerShell** и выполните:

```powershell
nvidia-smi
```

**Что должно быть:**
- Вы видите название вашей видеокарты (например, `NVIDIA GeForce RTX 4070`)
- Указана версия CUDA (например, `CUDA Version: 13.0`)

**Если команда не найдена** - у вас нет NVIDIA GPU или не установлены драйверы. GPU ускорение недоступно.

---

## 📥 Шаг 2: Установка PaddlePaddle GPU

### A) Деактивируйте виртуальное окружение (если активно)
```powershell
deactivate
```

### Б) Активируйте окружение проекта
```powershell
cd C:\www\game_transleter
.\venv\Scripts\activate
```

### В) Установите GPU версию

**Для CUDA 12.x и 13.x (RTX 30xx, RTX 40xx):**
```powershell
pip install paddlepaddle-gpu==2.6.2
```

**Для CUDA 11.x (GTX 10xx, RTX 20xx):**
```powershell
pip install paddlepaddle-gpu==2.6.1
```

---

## ✅ Шаг 3: Проверка установки

```powershell
python -c "import paddle; print('GPU available:', paddle.device.is_compiled_with_cuda())"
```

**Ожидаемый результат:**
```
GPU available: True
```

Если видите `True` - всё отлично! GPU будет использоваться автоматически.

Если видите `False` - GPU недоступен, приложение будет работать на CPU.

---

## 🎮 Шаг 4: Запуск приложения

```powershell
python main.py
```

В логах вы должны увидеть:
```
GPU detected - using GPU acceleration
```

Время OCR должно значительно уменьшиться!

---

## ❌ Проблемы и решения

### Ошибка: "Could not find a version that satisfies the requirement"

Попробуйте другую версию:
```powershell
pip install paddlepaddle-gpu==2.6.1
```

### Ошибка: "DLL load failed" или "CUDA not found"

1. Обновите драйверы NVIDIA: https://www.nvidia.com/Download/index.aspx
2. Перезагрузите компьютер
3. Попробуйте установку снова

### GPU не обнаруживается (показывает CPU)

Возможно установлена CPU версия. Переустановите:
```powershell
pip uninstall paddlepaddle paddlepaddle-gpu
pip install paddlepaddle-gpu==2.6.2
```

---

## 💡 Для пользователей без GPU

Приложение автоматически будет работать на CPU. Никаких дополнительных действий не требуется!

Используется версия:
```powershell
pip install paddlepaddle==3.0.0b2
```

---

## 📊 Сравнение производительности

| Конфигурация | OCR время | Общее время |
|--------------|-----------|-------------|
| **CPU (Intel/AMD)** | ~18000ms | ~20000ms |
| **GPU (RTX 4070)** | ~2000-4000ms | ~4000-6000ms |
| **Ускорение** | **4-9x** | **3-5x** |

---

## 🆘 Помощь

Если что-то не работает:
1. Проверьте версию CUDA: `nvidia-smi`
2. Проверьте установку: `python -c "import paddle; print(paddle.device.get_device())"`
3. Посмотрите логи: `logs/app.log`

Можете продолжить использовать CPU версию - приложение всё равно работает быстро! 🚀
