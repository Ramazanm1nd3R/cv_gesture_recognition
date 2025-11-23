import cv2
import mediapipe as mp
import numpy as np

class GestureDebugger:
    """
    Инструмент для отладки и визуализации распознавания жестов
    Показывает все 21 точку руки с индексами
    """
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
    def count_fingers(self, hand_landmarks):
        """Подсчёт пальцев с детальной информацией"""
        fingers = []
        tip_ids = [4, 8, 12, 16, 20]
        finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
        
        # Большой палец
        thumb_up = hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x
        fingers.append(1 if thumb_up else 0)
        
        # Остальные пальцы
        for id in range(1, 5):
            finger_up = hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id] - 2].y
            fingers.append(1 if finger_up else 0)
        
        return fingers, finger_names
    
    def draw_finger_status(self, frame, fingers, finger_names):
        """Рисует статус каждого пальца"""
        h, w, _ = frame.shape
        
        # Панель справа
        panel_x = w - 250
        y_offset = 50
        
        # Заголовок
        cv2.putText(frame, "Finger Status:", 
                   (panel_x, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        y_offset += 40
        
        # Статус каждого пальца
        for i, (name, status) in enumerate(zip(finger_names, fingers)):
            color = (0, 255, 0) if status == 1 else (0, 0, 255)
            status_text = "UP" if status == 1 else "DOWN"
            
            cv2.putText(frame, f"{name}: {status_text}", 
                       (panel_x, y_offset + i * 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Бинарный код жеста
        y_offset += len(fingers) * 30 + 20
        binary = ''.join(map(str, fingers))
        cv2.putText(frame, f"Pattern: {binary}", 
                   (panel_x, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    def draw_landmarks_with_ids(self, frame, hand_landmarks):
        """Рисует landmarks с их ID"""
        h, w, _ = frame.shape
        
        # Рисуем соединения
        self.mp_draw.draw_landmarks(
            frame, 
            hand_landmarks, 
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
            self.mp_draw.DrawingSpec(color=(255, 0, 255), thickness=2)
        )
        
        # Добавляем ID к каждой точке
        for id, landmark in enumerate(hand_landmarks.landmark):
            cx, cy = int(landmark.x * w), int(landmark.y * h)
            
            # Разные цвета для разных типов точек
            if id in [4, 8, 12, 16, 20]:  # Кончики пальцев
                color = (0, 255, 255)
            elif id == 0:  # Запястье
                color = (255, 0, 0)
            else:
                color = (255, 255, 255)
            
            cv2.circle(frame, (cx, cy), 5, color, -1)
            cv2.putText(frame, str(id), (cx + 10, cy - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
    
    def draw_legend(self, frame):
        """Рисует легенду landmark точек"""
        h, w, _ = frame.shape
        y_offset = h - 200
        
        legend_items = [
            ("0: Wrist", (255, 0, 0)),
            ("1-4: Thumb", (255, 255, 255)),
            ("5-8: Index", (255, 255, 255)),
            ("9-12: Middle", (255, 255, 255)),
            ("13-16: Ring", (255, 255, 255)),
            ("17-20: Pinky", (255, 255, 255)),
            ("Tips: 4,8,12,16,20", (0, 255, 255))
        ]
        
        for i, (text, color) in enumerate(legend_items):
            cv2.putText(frame, text, (10, y_offset + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    def run(self):
        """Основной цикл отладчика"""
        cap = cv2.VideoCapture(0)
        
        print("🔍 Gesture Debugger")
        print("=" * 50)
        print("Этот режим показывает:")
        print("  - Все 21 точки руки с номерами")
        print("  - Статус каждого пальца (UP/DOWN)")
        print("  - Бинарный паттерн жеста")
        print("  - Координаты ключевых точек")
        print("=" * 50)
        print("Нажмите 'q' для выхода")
        
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
            
            # Отзеркаливание и подготовка
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Детекция
            results = self.hands.process(rgb_frame)
            
            # Заголовок
            cv2.putText(frame, "Gesture Debugger - Show your hand", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Рисуем landmarks с ID
                    self.draw_landmarks_with_ids(frame, hand_landmarks)
                    
                    # Анализируем пальцы
                    fingers, finger_names = self.count_fingers(hand_landmarks)
                    
                    # Показываем статус пальцев
                    self.draw_finger_status(frame, fingers, finger_names)
                    
                    # Показываем координаты ключевых точек
                    wrist = hand_landmarks.landmark[0]
                    cv2.putText(frame, f"Wrist: ({wrist.x:.2f}, {wrist.y:.2f})", 
                               (10, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            else:
                cv2.putText(frame, "No hand detected", 
                           (w//2 - 100, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Легенда
            self.draw_legend(frame)
            
            # Показываем
            cv2.imshow('Gesture Debugger', frame)
            
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        self.hands.close()

if __name__ == "__main__":
    debugger = GestureDebugger()
    debugger.run()
