import cv2
import mediapipe as mp
import time
import subprocess
import platform
import webbrowser
import json
import os

class AdvancedGestureController:
    """
    Продвинутая версия контроллера жестов с:
    - Настраиваемыми действиями через JSON
    - Статистикой использования
    - Расширенными жестами
    """
    
    def __init__(self, config_file="gesture_config.json"):
        # MediaPipe инициализация
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Конфигурация
        self.config_file = config_file
        self.load_config()
        
        # Cooldown для предотвращения спама
        self.last_gesture_time = 0
        self.gesture_cooldown = 2
        
        # Статистика
        self.gesture_stats = {}
        
        # ОС
        self.os_type = platform.system()
        
        # Цвета для отрисовки
        self.colors = {
            "rock": (255, 0, 255),      # Фиолетовый
            "middle_finger": (0, 0, 255),  # Красный
            "peace": (255, 255, 0),     # Голубой
            "thumbs_up": (0, 255, 0),   # Зелёный
            "ok_sign": (255, 165, 0),   # Оранжевый
            "fist": (128, 128, 128),    # Серый
            "open_palm": (255, 255, 255) # Белый
        }
    
    def load_config(self):
        """Загружает конфигурацию из JSON или создаёт дефолтную"""
        default_config = {
            "gestures": {
                "rock": {
                    "action": "open_url",
                    "target": "https://open.spotify.com",
                    "description": "Открыть Spotify"
                },
                "middle_finger": {
                    "action": "open_url",
                    "target": "https://www.google.com/search?q=interesting+fact&tbm=isch",
                    "description": "Интересный факт"
                },
                "peace": {
                    "action": "open_url",
                    "target": "https://www.youtube.com",
                    "description": "Открыть YouTube"
                },
                "thumbs_up": {
                    "action": "open_app",
                    "target": "calculator",
                    "description": "Калькулятор"
                },
                "fist": {
                    "action": "command",
                    "target": "echo 'Кулак!'",
                    "description": "Системная команда"
                }
            }
        }
        
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            self.config = default_config
            self.save_config()
    
    def save_config(self):
        """Сохраняет конфигурацию в JSON"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
    
    def count_fingers(self, hand_landmarks):
        """Подсчитывает поднятые пальцы"""
        fingers = []
        tip_ids = [4, 8, 12, 16, 20]
        
        # Большой палец
        if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x:
            fingers.append(1)
        else:
            fingers.append(0)
        
        # Остальные пальцы
        for id in range(1, 5):
            if hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id] - 2].y:
                fingers.append(1)
            else:
                fingers.append(0)
        
        return fingers
    
    def detect_gesture(self, fingers):
        """Расширенное распознавание жестов"""
        # Рок 🤘
        if fingers == [0, 1, 0, 0, 1]:
            return "rock"
        
        # Средний палец 🖕
        elif fingers == [0, 0, 1, 0, 0]:
            return "middle_finger"
        
        # Peace ✌️
        elif fingers == [0, 1, 1, 0, 0]:
            return "peace"
        
        # Thumbs up 👍
        elif fingers == [1, 0, 0, 0, 0]:
            return "thumbs_up"
        
        # OK знак 👌 (все пальцы, но можно уточнить)
        elif fingers == [1, 1, 1, 1, 1]:
            return "open_palm"
        
        # Кулак ✊
        elif fingers == [0, 0, 0, 0, 0]:
            return "fist"
        
        # Указательный палец☝️
        elif fingers == [0, 1, 0, 0, 0]:
            return "pointing"
        
        # Shaka 🤙
        elif fingers == [1, 0, 0, 0, 1]:
            return "shaka"
        
        return "unknown"
    
    def execute_action(self, gesture):
        """Выполняет действие на основе конфигурации"""
        current_time = time.time()
        
        if current_time - self.last_gesture_time < self.gesture_cooldown:
            return
        
        if gesture not in self.config["gestures"]:
            return
        
        # Обновляем статистику
        self.gesture_stats[gesture] = self.gesture_stats.get(gesture, 0) + 1
        
        action_config = self.config["gestures"][gesture]
        action_type = action_config["action"]
        target = action_config["target"]
        
        print(f"🎯 Жест: {gesture} - {action_config['description']}")
        
        try:
            if action_type == "open_url":
                webbrowser.open(target)
            
            elif action_type == "open_app":
                self.open_application(target)
            
            elif action_type == "command":
                os.system(target)
            
            elif action_type == "script":
                subprocess.Popen(["python", target])
            
            self.last_gesture_time = current_time
            
        except Exception as e:
            print(f"❌ Ошибка выполнения: {e}")
    
    def open_application(self, app_name):
        """Открывает приложение в зависимости от ОС"""
        apps = {
            "calculator": {
                "Windows": "calc.exe",
                "Darwin": "Calculator",
                "Linux": "gnome-calculator"
            },
            "notepad": {
                "Windows": "notepad.exe",
                "Darwin": "TextEdit",
                "Linux": "gedit"
            },
            "browser": {
                "Windows": "chrome.exe",
                "Darwin": "Safari",
                "Linux": "firefox"
            }
        }
        
        if app_name in apps:
            cmd = apps[app_name].get(self.os_type)
            if cmd:
                if self.os_type == "Darwin":
                    subprocess.Popen(["open", "-a", cmd])
                else:
                    subprocess.Popen([cmd])
    
    def draw_info_panel(self, frame, gesture, fps):
        """Рисует информационную панель на кадре"""
        h, w, _ = frame.shape
        
        # Полупрозрачная панель сверху
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Информация о жесте
        color = self.colors.get(gesture, (255, 255, 255))
        cv2.putText(frame, f"Gesture: {gesture.upper()}", 
                   (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        # FPS
        cv2.putText(frame, f"FPS: {int(fps)}", 
                   (w - 150, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Cooldown индикатор
        cooldown_remaining = max(0, self.gesture_cooldown - (time.time() - self.last_gesture_time))
        if cooldown_remaining > 0:
            cv2.putText(frame, f"Cooldown: {cooldown_remaining:.1f}s", 
                       (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Статистика
        if self.gesture_stats:
            stats_text = " | ".join([f"{k}: {v}" for k, v in list(self.gesture_stats.items())[:3]])
            cv2.putText(frame, stats_text, 
                       (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    def run(self):
        """Основной цикл с улучшенным UI"""
        cap = cv2.VideoCapture(0)
        
        # Для FPS
        prev_time = 0
        
        print("🚀 Advanced Gesture Controller")
        print("=" * 50)
        print("Доступные жесты:")
        for gesture, config in self.config["gestures"].items():
            print(f"  {gesture:15} → {config['description']}")
        print("=" * 50)
        print("Нажмите 'q' для выхода, 's' для статистики")
        
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
            
            # FPS расчёт
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if prev_time != 0 else 0
            prev_time = current_time
            
            # Отзеркаливание
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Детекция
            results = self.hands.process(rgb_frame)
            gesture = "none"
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Рисуем скелет руки
                    self.mp_draw.draw_landmarks(
                        frame, 
                        hand_landmarks, 
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(255, 0, 255), thickness=2)
                    )
                    
                    # Распознавание
                    fingers = self.count_fingers(hand_landmarks)
                    gesture = self.detect_gesture(fingers)
                    
                    if gesture != "unknown":
                        self.execute_action(gesture)
            
            # Рисуем UI
            self.draw_info_panel(frame, gesture, fps)
            
            # Показываем
            cv2.imshow('Advanced Gesture Controller', frame)
            
            # Управление
            key = cv2.waitKey(5) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                print("\n📊 Статистика жестов:")
                for gesture, count in sorted(self.gesture_stats.items(), key=lambda x: x[1], reverse=True):
                    print(f"  {gesture:15}: {count} раз")
        
        # Очистка
        cap.release()
        cv2.destroyAllWindows()
        self.hands.close()
        
        # Сохраняем статистику
        print(f"\n✅ Всего жестов выполнено: {sum(self.gesture_stats.values())}")

if __name__ == "__main__":
    controller = AdvancedGestureController()
    controller.run()
