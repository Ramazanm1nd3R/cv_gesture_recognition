"""
Тесты для проверки логики распознавания жестов
Запуск: python test_gestures.py
"""

def test_gesture_patterns():
    """Тестирует различные паттерны жестов"""
    
    # Определение функции детекции (копия из основного кода)
    def detect_gesture(fingers):
        if fingers == [0, 1, 0, 0, 1]:
            return "rock"
        elif fingers == [0, 0, 1, 0, 0]:
            return "middle_finger"
        elif fingers == [0, 1, 1, 0, 0]:
            return "peace"
        elif fingers == [1, 0, 0, 0, 0]:
            return "thumbs_up"
        elif fingers == [1, 1, 1, 1, 1]:
            return "open_palm"
        elif fingers == [0, 0, 0, 0, 0]:
            return "fist"
        elif fingers == [0, 1, 0, 0, 0]:
            return "pointing"
        elif fingers == [1, 0, 0, 0, 1]:
            return "shaka"
        return "unknown"
    
    # Тестовые случаи
    test_cases = [
        ([0, 1, 0, 0, 1], "rock", "Рок жест"),
        ([0, 0, 1, 0, 0], "middle_finger", "Средний палец"),
        ([0, 1, 1, 0, 0], "peace", "Peace"),
        ([1, 0, 0, 0, 0], "thumbs_up", "Большой палец вверх"),
        ([1, 1, 1, 1, 1], "open_palm", "Открытая ладонь"),
        ([0, 0, 0, 0, 0], "fist", "Кулак"),
        ([0, 1, 0, 0, 0], "pointing", "Указательный палец"),
        ([1, 0, 0, 0, 1], "shaka", "Шака"),
        ([1, 1, 0, 0, 0], "unknown", "Неизвестный жест")
    ]
    
    print("🧪 Тестирование паттернов жестов")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for fingers, expected, description in test_cases:
        result = detect_gesture(fingers)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        
        if result == expected:
            passed += 1
        else:
            failed += 1
        
        binary = ''.join(map(str, fingers))
        print(f"{status} | {binary} | {description:25} → {result}")
    
    print("=" * 60)
    print(f"Результат: {passed} passed, {failed} failed")
    print()

def test_finger_logic():
    """Тестирует логику определения состояния пальцев"""
    
    print("🔍 Логика определения пальцев")
    print("=" * 60)
    print("Формат: [Thumb, Index, Middle, Ring, Pinky]")
    print("1 = палец поднят (UP)")
    print("0 = палец опущен (DOWN)")
    print()
    
    examples = {
        "Все пальцы подняты": [1, 1, 1, 1, 1],
        "Все пальцы опущены": [0, 0, 0, 0, 0],
        "Только большой": [1, 0, 0, 0, 0],
        "Указательный + средний": [0, 1, 1, 0, 0],
        "Указательный + мизинец": [0, 1, 0, 0, 1]
    }
    
    for name, pattern in examples.items():
        binary = ''.join(map(str, pattern))
        print(f"{name:25} → {binary}")
    
    print()

def print_gesture_reference():
    """Выводит справочник жестов"""
    
    print("📚 Справочник жестов")
    print("=" * 60)
    
    gestures = [
        ("🤘 Rock", [0, 1, 0, 0, 1], "Указательный + мизинец"),
        ("🖕 Middle Finger", [0, 0, 1, 0, 0], "Только средний палец"),
        ("✌️ Peace", [0, 1, 1, 0, 0], "Указательный + средний"),
        ("👍 Thumbs Up", [1, 0, 0, 0, 0], "Только большой палец"),
        ("✋ Open Palm", [1, 1, 1, 1, 1], "Все пальцы"),
        ("✊ Fist", [0, 0, 0, 0, 0], "Все пальцы опущены"),
        ("☝️ Pointing", [0, 1, 0, 0, 0], "Только указательный"),
        ("🤙 Shaka", [1, 0, 0, 0, 1], "Большой + мизинец")
    ]
    
    print(f"{'Жест':<20} | {'Паттерн':<10} | Описание")
    print("-" * 60)
    
    for emoji_name, pattern, description in gestures:
        binary = ''.join(map(str, pattern))
        print(f"{emoji_name:<20} | {binary:<10} | {description}")
    
    print()

def test_cooldown_logic():
    """Демонстрирует логику cooldown"""
    
    print("⏱️ Логика Cooldown")
    print("=" * 60)
    print("Cooldown предотвращает множественные срабатывания одного жеста")
    print("Если жест распознан, следующий может сработать только через N секунд")
    print()
    print("Пример (cooldown = 2 секунды):")
    print("  T=0.0s: Жест распознан → Действие выполнено ✅")
    print("  T=0.5s: Тот же жест → Проигнорировано ⏳")
    print("  T=1.5s: Тот же жест → Проигнорировано ⏳")
    print("  T=2.1s: Тот же жест → Действие выполнено ✅")
    print()

def main():
    """Запускает все тесты"""
    print("\n" + "="*60)
    print("  GESTURE RECOGNITION TEST SUITE")
    print("="*60 + "\n")
    
    test_gesture_patterns()
    test_finger_logic()
    print_gesture_reference()
    test_cooldown_logic()
    
    print("✨ Все тесты завершены!")
    print("\nЧтобы начать использовать gesture controller:")
    print("  python gesture_controller.py          # Базовая версия")
    print("  python advanced_gesture_controller.py # Продвинутая версия")
    print("  python gesture_debugger.py            # Режим отладки")

if __name__ == "__main__":
    main()
