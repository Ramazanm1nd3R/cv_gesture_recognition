# 🏗️ Архитектура Gesture Controller

## Схема работы системы

```
┌─────────────────────────────────────────────────────────────────┐
│                         GESTURE CONTROLLER                       │
│                                                                   │
│  ┌────────────┐      ┌──────────────┐      ┌─────────────────┐ │
│  │   Камера   │ ───> │    OpenCV    │ ───> │  MediaPipe Hands│ │
│  │  (Webcam)  │      │ Video Capture│      │   Detection     │ │
│  └────────────┘      └──────────────┘      └─────────────────┘ │
│                                                      │            │
│                                                      ▼            │
│                                         ┌─────────────────────┐  │
│                                         │  21 Hand Landmarks  │  │
│                                         │   (x, y, z coords)  │  │
│                                         └─────────────────────┘  │
│                                                      │            │
│                                                      ▼            │
│                                         ┌─────────────────────┐  │
│                                         │  Finger Detection   │  │
│                                         │   count_fingers()   │  │
│                                         └─────────────────────┘  │
│                                                      │            │
│                                                      ▼            │
│                                         ┌─────────────────────┐  │
│                                         │ Gesture Recognition │  │
│                                         │  detect_gesture()   │  │
│                                         └─────────────────────┘  │
│                                                      │            │
│                                                      ▼            │
│                                         ┌─────────────────────┐  │
│                                         │  Cooldown Check     │  │
│                                         │  (anti-spam)        │  │
│                                         └─────────────────────┘  │
│                                                      │            │
│                                                      ▼            │
│                                         ┌─────────────────────┐  │
│                                         │  Action Executor    │  │
│                                         │ execute_action()    │  │
│                                         └─────────────────────┘  │
│                                                      │            │
│                       ┌──────────────────────────────┼───────────┐
│                       │                              │           │
│                       ▼                              ▼           ▼
│              ┌─────────────┐               ┌──────────────┐  ┌─────────┐
│              │  Open URL   │               │  Open App    │  │ Command │
│              │ webbrowser  │               │  subprocess  │  │ os.sys  │
│              └─────────────┘               └──────────────┘  └─────────┘
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## Поток данных

```
Видеопоток → Кадр → RGB конвертация → MediaPipe → Landmarks
                                                       │
                                                       ▼
                                                   Анализ пальцев
                                                       │
                                                       ▼
                                                   Жест (строка)
                                                       │
                                                       ▼
                                                   Действие
```

## Компоненты системы

### 1. Input Layer (Входной слой)
- **OpenCV VideoCapture**: Захват видео с камеры
- **Frame Processing**: Обработка и подготовка кадров

### 2. Detection Layer (Слой детекции)
- **MediaPipe Hands**: ML-модель для детекции рук
- **Landmark Extraction**: Извлечение 21 ключевой точки

### 3. Recognition Layer (Слой распознавания)
- **Finger State Analysis**: Определение состояния пальцев
- **Pattern Matching**: Сопоставление с известными жестами

### 4. Control Layer (Слой управления)
- **Cooldown Manager**: Предотвращение спама
- **Action Router**: Маршрутизация действий

### 5. Execution Layer (Слой выполнения)
- **URL Opener**: Открытие веб-страниц
- **App Launcher**: Запуск приложений
- **Command Executor**: Выполнение системных команд

## Структура данных

### Hand Landmarks (21 точка)
```
Индекс | Название           | Использование
-------|--------------------|------------------
0      | WRIST              | Базовая точка
1-4    | THUMB              | Большой палец
5-8    | INDEX_FINGER       | Указательный
9-12   | MIDDLE_FINGER      | Средний
13-16  | RING_FINGER        | Безымянный
17-20  | PINKY              | Мизинец
```

### Finger State Array
```python
[thumb, index, middle, ring, pinky]
[  1  ,   1  ,   0   ,  0  ,   1  ]  # Пример: Rock gesture
```

### Configuration Structure
```json
{
    "gesture_name": {
        "action": "type",      // open_url, open_app, command, script
        "target": "value",     // URL, app name, command, path
        "description": "text"  // Human-readable description
    }
}
```

## Алгоритмы

### Определение состояния пальца

```python
# Для большого пальца
if landmark[4].x < landmark[3].x:
    finger_up = True

# Для остальных пальцев
if landmark[tip].y < landmark[tip-2].y:
    finger_up = True
```

### Cooldown механизм

```python
current_time = time.time()
time_since_last = current_time - last_gesture_time

if time_since_last >= cooldown:
    execute_action()
    last_gesture_time = current_time
```

## Файловая структура

```
gesture-controller/
├── gesture_controller.py           # Основной файл (базовая версия)
├── advanced_gesture_controller.py  # Продвинутая версия с GUI
├── gesture_debugger.py            # Инструмент отладки
├── test_gestures.py               # Тесты
├── example_script.py              # Пример кастомного скрипта
├── gesture_config.json            # Конфигурация жестов
├── requirements.txt               # Зависимости
├── README.md                      # Основная документация
├── USAGE_EXAMPLES.md              # Примеры использования
└── ARCHITECTURE.md                # Этот файл
```

## Зависимости

```
OpenCV (cv2)
    ↓
MediaPipe (mp)
    ↓
NumPy (косвенно через MediaPipe)
    ↓
Python Standard Library
    ├── subprocess
    ├── webbrowser
    ├── platform
    ├── json
    └── time
```

## Производительность

### Типичные характеристики:
- **FPS**: 30-60 (зависит от железа)
- **Latency**: 50-100ms (от жеста до действия)
- **CPU Usage**: 10-20% (на среднем ПК)
- **RAM**: ~200MB

### Оптимизация:
- Уменьшение разрешения видео
- Понижение FPS камеры
- Детекция только одной руки
- Снижение параметров confidence

## Безопасность

### Уровни защиты:
1. **Cooldown**: Защита от случайных множественных срабатываний
2. **Gesture Validation**: Проверка валидности паттерна
3. **Action Sandboxing**: Изоляция выполнения действий
4. **User Confirmation**: Опциональное подтверждение для критичных действий

## Расширяемость

### Точки расширения:
1. **Новые жесты**: Добавление через `detect_gesture()`
2. **Новые действия**: Добавление через `execute_action()`
3. **Конфигурация**: JSON файл для настройки
4. **Плагины**: Система для добавления новых модулей

## Мультиплатформенность

```
┌──────────────┬───────────────────────┬──────────────────────┐
│   Platform   │   Primary Support     │   Fallback          │
├──────────────┼───────────────────────┼──────────────────────┤
│   Windows    │   Native apps         │   Web URLs          │
│   macOS      │   Native apps         │   Web URLs          │
│   Linux      │   GNOME/KDE apps      │   Web URLs          │
└──────────────┴───────────────────────┴──────────────────────┘
```

## Будущие улучшения

### Планируется:
- [ ] Распознавание динамических жестов (свайпы)
- [ ] Поддержка двух рук одновременно
- [ ] Голосовые команды + жесты
- [ ] Web-интерфейс для настройки
- [ ] Машинное обучение для кастомных жестов
- [ ] Интеграция с умным домом
- [ ] Мобильное приложение
- [ ] Облачная синхронизация настроек

---

**Версия**: 1.0  
**Автор**: Gesture Controller Team  
**Дата**: 2025
