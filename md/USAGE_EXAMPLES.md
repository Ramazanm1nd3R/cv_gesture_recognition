# 🎯 Примеры использования и кастомизации

## Содержание
1. [Базовое использование](#базовое-использование)
2. [Продвинутая кастомизация](#продвинутая-кастомизация)
3. [Создание своих жестов](#создание-своих-жестов)
4. [Интеграция с другими приложениями](#интеграция)
5. [Решение проблем](#решение-проблем)

---

## Базовое использование

### Запуск простой версии
```bash
python gesture_controller.py
```

### Запуск продвинутой версии
```bash
python advanced_gesture_controller.py
```

### Режим отладки (для тестирования жестов)
```bash
python gesture_debugger.py
```

---

## Продвинутая кастомизация

### Изменение конфигурации через JSON

Файл `gesture_config.json` позволяет настроить любые действия:

```json
{
    "gestures": {
        "rock": {
            "action": "open_url",
            "target": "https://open.spotify.com",
            "description": "Открыть Spotify"
        }
    }
}
```

### Типы действий

#### 1. Открыть URL
```json
{
    "peace": {
        "action": "open_url",
        "target": "https://youtube.com",
        "description": "YouTube"
    }
}
```

#### 2. Открыть приложение
```json
{
    "thumbs_up": {
        "action": "open_app",
        "target": "calculator",
        "description": "Калькулятор"
    }
}
```

Доступные приложения:
- `calculator` - Калькулятор
- `notepad` - Блокнот
- `browser` - Браузер

#### 3. Выполнить системную команду
```json
{
    "fist": {
        "action": "command",
        "target": "echo 'Hello World'",
        "description": "Вывести текст"
    }
}
```

Примеры команд:
- **Windows**: `"start notepad.exe"`
- **macOS**: `"open -a Safari"`
- **Linux**: `"gnome-calculator"`

#### 4. Запустить Python скрипт
```json
{
    "shaka": {
        "action": "script",
        "target": "my_script.py",
        "description": "Запустить скрипт"
    }
}
```

---

## Создание своих жестов

### Шаг 1: Определите паттерн пальцев

Формат: `[Большой, Указательный, Средний, Безымянный, Мизинец]`
- `1` = палец поднят
- `0` = палец опущен

Примеры:
```python
[0, 1, 0, 0, 1]  # Рок: указательный + мизинец
[1, 0, 0, 0, 0]  # Большой палец вверх
[0, 1, 1, 0, 0]  # Peace: указательный + средний
```

### Шаг 2: Добавьте в код

В файле `gesture_controller.py` найдите функцию `detect_gesture()`:

```python
def detect_gesture(self, fingers):
    # Добавьте свой жест
    if fingers == [1, 1, 0, 0, 0]:  # Большой + указательный
        return "my_custom_gesture"
    
    # ... остальные жесты
```

### Шаг 3: Добавьте действие

В функции `execute_action()`:

```python
def execute_action(self, gesture):
    # ... existing code ...
    
    elif gesture == "my_custom_gesture":
        print("🎉 Мой жест!")
        # Ваше действие
        self.last_gesture_time = current_time
```

---

## Интеграция с другими приложениями

### 1. Управление медиа-плеером

**Воспроизведение/пауза:**
```python
import pyautogui

def media_play_pause():
    pyautogui.press('playpause')
```

**Следующий трек:**
```python
def media_next():
    pyautogui.press('nexttrack')
```

### 2. Управление презентацией

**Следующий слайд:**
```python
def next_slide():
    pyautogui.press('right')
```

**Предыдущий слайд:**
```python
def prev_slide():
    pyautogui.press('left')
```

### 3. Управление громкостью

```python
def volume_up():
    pyautogui.press('volumeup')

def volume_down():
    pyautogui.press('volumedown')
```

### 4. Скриншот

```python
def take_screenshot():
    import pyautogui
    screenshot = pyautogui.screenshot()
    screenshot.save('screenshot.png')
```

### 5. Управление умным домом (через API)

```python
import requests

def turn_on_lights():
    # Пример для Philips Hue
    requests.put(
        'http://192.168.1.100/api/YOUR_TOKEN/lights/1/state',
        json={'on': True}
    )
```

---

## Примеры скриптов для жестов

### Скрипт 1: Открыть случайный сайт

```python
# random_site.py
import random
import webbrowser

sites = [
    "https://github.com/trending",
    "https://news.ycombinator.com",
    "https://reddit.com/r/programming"
]

webbrowser.open(random.choice(sites))
```

### Скрипт 2: Отправить уведомление

```python
# notify.py
import platform

def send_notification(title, message):
    os_type = platform.system()
    
    if os_type == "Windows":
        from win10toast import ToastNotifier
        toaster = ToastNotifier()
        toaster.show_toast(title, message)
    
    elif os_type == "Darwin":  # macOS
        import subprocess
        subprocess.run([
            'osascript', '-e',
            f'display notification "{message}" with title "{title}"'
        ])
    
    elif os_type == "Linux":
        import subprocess
        subprocess.run(['notify-send', title, message])

send_notification("Gesture Detected!", "Your gesture was recognized!")
```

### Скрипт 3: Логирование действий

```python
# log_gesture.py
from datetime import datetime

with open('gesture_log.txt', 'a') as f:
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    f.write(f"{timestamp} - Gesture executed\n")
```

---

## Решение проблем

### Проблема: Камера не работает

**Решение 1:** Проверьте разрешения камеры
```bash
# Linux
v4l2-ctl --list-devices

# macOS
# Системные настройки > Конфиденциальность > Камера
```

**Решение 2:** Измените индекс камеры
```python
cap = cv2.VideoCapture(1)  # Попробуйте 1, 2, 3...
```

### Проблема: Жесты распознаются неточно

**Решение 1:** Улучшите освещение
- Используйте хорошее освещение спереди
- Избегайте контрового света

**Решение 2:** Настройте параметры уверенности
```python
self.hands = self.mp_hands.Hands(
    min_detection_confidence=0.5,  # Уменьшите до 0.5
    min_tracking_confidence=0.5
)
```

**Решение 3:** Покажите руку ближе к камере

### Проблема: MediaPipe не устанавливается

```bash
# Попробуйте с явным указанием версии
pip install mediapipe==0.10.8 --break-system-packages

# Или используйте conda
conda install -c conda-forge mediapipe
```

### Проблема: Слишком частые срабатывания

**Решение:** Увеличьте cooldown
```python
self.gesture_cooldown = 3  # Увеличьте до 3 секунд
```

---

## Оптимизация производительности

### 1. Уменьшите разрешение видео
```python
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
```

### 2. Уменьшите FPS
```python
# В цикле
if cv2.waitKey(10) & 0xFF == ord('q'):  # Увеличьте delay
    break
```

### 3. Детектируйте только одну руку
```python
self.hands = self.mp_hands.Hands(
    max_num_hands=1  # Уже установлено
)
```

---

## Безопасность

### Рекомендации:
1. **Не выполняйте опасные команды** через жесты
2. **Используйте cooldown** чтобы избежать случайных действий
3. **Тестируйте новые команды** в безопасном окружении
4. **Не давайте скриптам права администратора** без необходимости

---

## Идеи для проектов

### 1. Игровой контроллер
Используйте жесты для управления играми

### 2. Умный дом
Управляйте освещением, термостатом через жесты

### 3. Презентации
Переключайте слайды жестами

### 4. Музыкальный контроллер
Управляйте плеером без касания

### 5. Доступность
Помощь людям с ограниченными возможностями

### 6. Виртуальная мышь
Управляйте курсором жестами

### 7. Видео-редактирование
Быстрое управление таймлайном

### 8. 3D-моделирование
Вращение, масштабирование объектов

---

## Дополнительные ресурсы

- [MediaPipe Hands](https://google.github.io/mediapipe/solutions/hands.html)
- [OpenCV Documentation](https://docs.opencv.org/)
- [PyAutoGUI Documentation](https://pyautogui.readthedocs.io/)

---

**Приятного использования! 🚀**

Если есть вопросы или предложения, создавайте issues на GitHub!
