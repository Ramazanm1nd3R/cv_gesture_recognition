# 🔬 Подробное объяснение стека технологий

## Содержание
1. [OpenCV - Компьютерное зрение](#opencv)
2. [MediaPipe - Детекция рук](#mediapipe)
3. [Python стандартная библиотека](#python-stdlib)
4. [Как всё работает вместе](#integration)

---

## 1. OpenCV - Компьютерное зрение

### Что это?
**OpenCV** (Open Source Computer Vision Library) - библиотека для обработки изображений и видео.

### Зачем нужна в проекте?
```python
cap = cv2.VideoCapture(0)  # Открываем камеру
success, frame = cap.read()  # Читаем кадр
frame = cv2.flip(frame, 1)   # Отзеркаливаем
cv2.imshow('Window', frame)  # Показываем на экране
```

### Основные функции в проекте:

#### 1. `cv2.VideoCapture(0)`
```python
cap = cv2.VideoCapture(0)
```
- Открывает веб-камеру (0 = первая камера)
- Возвращает объект для чтения кадров
- **Аналогия**: Открытие видеофайла для чтения

#### 2. `cap.read()`
```python
success, frame = cap.read()
```
- `success`: True/False - успешно ли считался кадр
- `frame`: NumPy массив с изображением (высота × ширина × 3 канала RGB)
- **Частота**: ~30 раз в секунду

#### 3. `cv2.flip(frame, 1)`
```python
frame = cv2.flip(frame, 1)
```
- Отзеркаливает изображение горизонтально
- **Зачем**: Чтобы движения рук были естественными (как в зеркале)

#### 4. `cv2.cvtColor()`
```python
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
```
- Конвертирует цветовое пространство
- OpenCV использует BGR, MediaPipe использует RGB
- **Важно**: Без этого MediaPipe не будет работать правильно

#### 5. `cv2.imshow()` и `cv2.waitKey()`
```python
cv2.imshow('Window Name', frame)
key = cv2.waitKey(5)  # Ждём 5мс для обработки событий
```
- Показывает окно с видео
- `waitKey` обрабатывает события клавиатуры и обновляет окно

#### 6. Рисование на кадре
```python
# Текст
cv2.putText(frame, "Hello", (10, 50), 
           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

# Прямоугольник
cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

# Круг
cv2.circle(frame, (cx, cy), radius, (0, 0, 255), -1)
```

### Формат изображения в OpenCV

```python
frame.shape  # (480, 640, 3)
             # ↑    ↑    ↑
             # Высота, Ширина, Каналы (B, G, R)

# Доступ к пикселю
pixel = frame[y, x]  # [Blue, Green, Red]
```

---

## 2. MediaPipe - Детекция рук

### Что это?
**MediaPipe** - набор ML-решений от Google для обработки медиа (руки, лицо, поза).

### Модель MediaPipe Hands

#### Как работает внутри?
```
Входное изображение
       ↓
  CNN (ResNet-like)
       ↓
  Детекция ладони (Palm Detection)
       ↓
  Определение 21 ключевой точки (Landmark Detection)
       ↓
  21 координата (x, y, z)
```

#### Архитектура нейросети:
- **Palm Detection**: Находит область ладони на изображении
- **Hand Landmark Model**: Находит 21 точку на руке
- **Размер модели**: ~3MB
- **Скорость**: 30-60 FPS на CPU
- **Точность**: ~95% в хороших условиях

### 21 ключевая точка руки

```
        8   12  16  20   ← Кончики пальцев (Tips)
        |   |   |   |
        7   11  15  19   ← Верхние фаланги (DIP)
        |   |   |   |
        6   10  14  18   ← Средние фаланги (PIP)
        |   |   |   |
    4 - 5 - 9 - 13- 17   ← Основания пальцев (MCP)
    |   |
    3   |
    |   2
    |   |
    0 - 1                ← Запястье (Wrist)

Индексы по пальцам:
- Thumb (Большой): 1, 2, 3, 4
- Index (Указательный): 5, 6, 7, 8
- Middle (Средний): 9, 10, 11, 12
- Ring (Безымянный): 13, 14, 15, 16
- Pinky (Мизинец): 17, 18, 19, 20
```

### Использование в коде

#### Инициализация
```python
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,  # False = видео, True = статичное изображение
    max_num_hands=1,          # Максимум рук для детекции
    min_detection_confidence=0.7,  # Порог для первичной детекции
    min_tracking_confidence=0.7    # Порог для трекинга
)
```

**Параметры подробно:**

1. **static_image_mode**
   - `False`: Оптимизирован для видео (используется трекинг между кадрами)
   - `True`: Каждый кадр обрабатывается независимо

2. **max_num_hands**
   - 1-2: Сколько рук искать
   - **Больше рук = медленнее работа**

3. **min_detection_confidence**
   - 0.0-1.0: Насколько модель должна быть уверена, что это рука
   - Выше = меньше ложных срабатываний
   - Ниже = больше рук детектируется

4. **min_tracking_confidence**
   - 0.0-1.0: Порог для продолжения трекинга
   - Если confidence падает ниже, запускается новая детекция

#### Обработка кадра
```python
# Конвертируем в RGB (MediaPipe требует RGB)
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

# Обрабатываем
results = hands.process(rgb_frame)

# Результаты
if results.multi_hand_landmarks:
    for hand_landmarks in results.multi_hand_landmarks:
        # hand_landmarks.landmark[i] - i-я точка
        # .x, .y, .z - координаты (0.0-1.0 нормализованные)
        pass
```

#### Структура landmark
```python
landmark = hand_landmarks.landmark[8]  # Кончик указательного пальца

# Координаты (нормализованные 0-1)
x = landmark.x  # 0.0 (левый край) - 1.0 (правый край)
y = landmark.y  # 0.0 (верх) - 1.0 (низ)
z = landmark.z  # Глубина (относительно запястья)

# Преобразование в пиксели
h, w, _ = frame.shape
pixel_x = int(x * w)
pixel_y = int(y * h)
```

### Визуализация landmarks

```python
mp_draw = mp.solutions.drawing_utils

mp_draw.draw_landmarks(
    frame,                              # Изображение
    hand_landmarks,                     # Landmarks
    mp_hands.HAND_CONNECTIONS,         # Соединения между точками
    mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),  # Точки
    mp_draw.DrawingSpec(color=(255, 0, 255), thickness=2)                  # Линии
)
```

---

## 3. Python стандартная библиотека

### 3.1 subprocess
Запуск внешних программ:

```python
import subprocess

# Открыть приложение
subprocess.Popen(["notepad.exe"])  # Windows
subprocess.Popen(["open", "-a", "Safari"])  # macOS
subprocess.Popen(["gedit"])  # Linux

# Выполнить команду и получить вывод
result = subprocess.run(["ls", "-l"], capture_output=True)
print(result.stdout)
```

### 3.2 webbrowser
Открытие URL:

```python
import webbrowser

# Открыть в браузере по умолчанию
webbrowser.open("https://google.com")

# Открыть в новой вкладке
webbrowser.open_new_tab("https://github.com")

# Открыть в новом окне
webbrowser.open_new("https://youtube.com")
```

### 3.3 platform
Определение ОС:

```python
import platform

os_type = platform.system()
# 'Windows', 'Darwin' (macOS), 'Linux'

if os_type == "Windows":
    # Windows-специфичный код
elif os_type == "Darwin":
    # macOS-специфичный код
elif os_type == "Linux":
    # Linux-специфичный код
```

### 3.4 json
Работа с конфигурацией:

```python
import json

# Чтение
with open('config.json', 'r') as f:
    config = json.load(f)

# Запись
with open('config.json', 'w') as f:
    json.dump(config, f, indent=4, ensure_ascii=False)
```

### 3.5 time
Работа с временем:

```python
import time

# Текущее время (секунды с 1970)
current_time = time.time()

# Задержка
time.sleep(2)  # 2 секунды

# Cooldown logic
if current_time - last_time > cooldown:
    # Выполнить действие
    last_time = current_time
```

---

## 4. Как всё работает вместе

### Полный цикл обработки кадра

```python
# 1. Захват кадра (OpenCV)
success, frame = cap.read()          # ~16ms @ 60FPS
frame = cv2.flip(frame, 1)           # ~1ms

# 2. Конвертация цвета (OpenCV)
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # ~2ms

# 3. Детекция рук (MediaPipe)
results = hands.process(rgb_frame)   # ~20-40ms

# 4. Если рука найдена
if results.multi_hand_landmarks:
    # 5. Анализ landmarks (Наш код)
    fingers = count_fingers(hand_landmarks)  # ~1ms
    
    # 6. Распознавание жеста (Наш код)
    gesture = detect_gesture(fingers)        # <1ms
    
    # 7. Проверка cooldown (Наш код)
    if can_execute():                        # <1ms
        # 8. Выполнение действия (Python stdlib)
        execute_action(gesture)              # ~10-50ms

# 9. Отрисовка UI (OpenCV)
draw_info(frame)                     # ~5ms

# 10. Показ кадра (OpenCV)
cv2.imshow('Window', frame)          # ~2ms

# Итого: ~50-120ms на кадр = 8-20 FPS
```

### Распределение времени

```
┌─────────────────────────────────────────────────────────┐
│         Профайл производительности (типичный)           │
├─────────────────────────────────────────────────────────┤
│ Захват кадра          ████░░░░░░░░  16ms  (20%)        │
│ MediaPipe детекция    ████████████  40ms  (50%)        │
│ Наш код (анализ)      ██░░░░░░░░░░   8ms  (10%)        │
│ Отрисовка UI          ████░░░░░░░░  12ms  (15%)        │
│ Прочее                ██░░░░░░░░░░   4ms   (5%)        │
├─────────────────────────────────────────────────────────┤
│ ИТОГО                               80ms  (100%)       │
│ FPS                                 12.5               │
└─────────────────────────────────────────────────────────┘
```

### Оптимизация

#### Узкое место: MediaPipe
**Решения:**
1. Уменьшить разрешение входного изображения
2. Снизить `min_detection_confidence`
3. Использовать `max_num_hands=1`
4. Пропускать кадры (обрабатывать каждый 2-й)

```python
# Оптимизация 1: Уменьшить разрешение
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Оптимизация 2: Меньше confidence
hands = mp_hands.Hands(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Оптимизация 3: Пропуск кадров
frame_count = 0
if frame_count % 2 == 0:  # Каждый второй кадр
    results = hands.process(rgb_frame)
frame_count += 1
```

---

## Почему именно этот стек?

### ✅ Преимущества

1. **OpenCV**
   - Стандарт индустрии для CV
   - Огромное сообщество
   - Отличная документация

2. **MediaPipe**
   - Бесплатно
   - Работает локально (без интернета)
   - Быстро (оптимизировано Google)
   - Точно (~95% accuracy)
   - Легко использовать

3. **Python**
   - Простой синтаксис
   - Много библиотек
   - Кроссплатформенный

### ❌ Альтернативы (почему не используем)

1. **TensorFlow Hands** - Сложнее в использовании, MediaPipe проще
2. **OpenPose** - Медленнее, требует GPU
3. **Leap Motion** - Требует специальное оборудование
4. **Azure Kinect** - Дорого, нужно оборудование

---

## Математика за кулисами

### Определение состояния пальца

```python
# Палец считается "поднятым" если кончик выше основания
tip_y = landmark[tip_id].y      # Например, 0.3
base_y = landmark[tip_id-2].y   # Например, 0.5

if tip_y < base_y:  # 0.3 < 0.5 (меньше y = выше на экране)
    finger_is_up = True
```

### Почему y координата "перевёрнута"?

```
Система координат изображения:
(0,0) ────────────> X
  │
  │
  │
  ▼
  Y

Поэтому: меньше Y = выше на экране
```

### Z координата (глубина)

```python
z = landmark.z  # Относительно запястья
# z < 0: ближе к камере
# z > 0: дальше от камеры
```

**Применение**: Можно использовать для 3D-жестов (например, "притянуть" или "оттолкнуть")

---

## Резюме

### Что делает каждая технология:

| Технология | Роль | Аналогия |
|-----------|------|----------|
| **OpenCV** | Работа с камерой и изображениями | "Глаза" системы |
| **MediaPipe** | Понимание что на изображении | "Мозг" системы |
| **Python stdlib** | Выполнение действий | "Руки" системы |
| **Наш код** | Логика жестов | "Мысли" системы |

### Порядок изучения (если хотите углубиться):

1. **Уровень 1**: Python basics, работа с файлами
2. **Уровень 2**: NumPy (массивы), основы изображений
3. **Уровень 3**: OpenCV basics (чтение/показ видео)
4. **Уровень 4**: MediaPipe (детекция объектов)
5. **Уровень 5**: Computer Vision (обработка изображений)
6. **Уровень 6**: Machine Learning (нейросети)

---

**Полезные ресурсы для изучения:**

- [OpenCV Tutorials](https://docs.opencv.org/master/d9/df8/tutorial_root.html)
- [MediaPipe Hands Guide](https://google.github.io/mediapipe/solutions/hands.html)
- [Python Subprocess](https://docs.python.org/3/library/subprocess.html)

---

Теперь вы понимаете каждую часть стека! 🎓
