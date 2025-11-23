import cv2
import mediapipe as mp
import time
import subprocess
import platform
import webbrowser
import os

class GestureController:
    def __init__(self):
        # Инициализация MediaPipe для детекции рук
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,  # Снизил для лучшей детекции
            min_tracking_confidence=0.6    # Снизил для более стабильного трекинга
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Для предотвращения множественных срабатываний
        self.last_gesture_time = 0
        self.gesture_cooldown = 2  # секунды между жестами
        
        # Операционная система
        self.os_type = platform.system()
        
    def count_fingers(self, hand_landmarks):
        """
        УЛУЧШЕННЫЙ алгоритм подсчёта пальцев
        Возвращает список: [большой, указательный, средний, безымянный, мизинец]
        """
        fingers = []
        tip_ids = [4, 8, 12, 16, 20]
        
        # Определяем какая рука (левая/правая)
        # Сравниваем позицию запястья и среднего пальца
        wrist_x = hand_landmarks.landmark[0].x
        middle_x = hand_landmarks.landmark[9].x
        is_right_hand = wrist_x < middle_x
        
        # БОЛЬШОЙ ПАЛЕЦ (улучшенная логика)
        thumb_tip = hand_landmarks.landmark[4]
        thumb_ip = hand_landmarks.landmark[3]
        thumb_mcp = hand_landmarks.landmark[2]
        
        # Проверяем по X и Y координатам
        if is_right_hand:
            # Для правой руки: кончик левее чем основание
            thumb_up = thumb_tip.x < thumb_ip.x
        else:
            # Для левой руки: кончик правее
            thumb_up = thumb_tip.x > thumb_ip.x
        
        # Дополнительная проверка по высоте
        if thumb_tip.y < thumb_mcp.y - 0.04:
            thumb_up = True
            
        fingers.append(1 if thumb_up else 0)
        
        # ОСТАЛЬНЫЕ ПАЛЬЦЫ (улучшенная логика с порогом)
        for id in range(1, 5):
            tip_y = hand_landmarks.landmark[tip_ids[id]].y
            pip_y = hand_landmarks.landmark[tip_ids[id] - 2].y
            
            # Добавляем порог для более стабильного распознавания
            threshold = 0.02  # Чувствительность
            
            if tip_y < pip_y - threshold:
                fingers.append(1)  # Палец поднят
            else:
                fingers.append(0)  # Палец опущен
                
        return fingers
    
    def detect_gesture(self, fingers):
        """
        УЛУЧШЕННОЕ определение жестов
        fingers: [большой, указательный, средний, безымянный, мизинец]
        1 = палец поднят, 0 = палец опущен
        """
        # Рок жест: указательный и мизинец подняты, остальные опущены
        if fingers == [0, 1, 0, 0, 1]:
            return "rock"
        
        # ФАК жест: ТОЛЬКО средний палец поднят (строго!)
        elif fingers == [0, 0, 1, 0, 0]:
            return "middle_finger"
        
        # Альтернативный фак (с большим пальцем)
        elif fingers == [1, 0, 1, 0, 0]:
            return "middle_finger"
        
        # Peace/Victory: указательный и средний подняты
        elif fingers == [0, 1, 1, 0, 0]:
            return "peace"
        
        # OK жест: все пальцы подняты
        elif fingers == [1, 1, 1, 1, 1]:
            return "open_palm"
        
        # Кулак: все пальцы опущены
        elif fingers == [0, 0, 0, 0, 0]:
            return "fist"
        
        # Большой палец вверх
        elif fingers == [1, 0, 0, 0, 0]:
            return "thumbs_up"
        
        # Указательный палец (pointing)
        elif fingers == [0, 1, 0, 0, 0]:
            return "pointing"
        
        # Shaka (большой + мизинец)
        elif fingers == [1, 0, 0, 0, 1]:
            return "shaka"
        
        # 3 пальца (указательный, средний, безымянный)
        elif fingers == [0, 1, 1, 1, 0]:
            return "three"
        
        # 4 пальца (без большого)
        elif fingers == [0, 1, 1, 1, 1]:
            return "four"
        
        return "unknown"
    
    def execute_action(self, gesture):
        """
        Выполняет действие в зависимости от жеста
        """
        current_time = time.time()
        
        # Проверка cooldown чтобы не спамить действиями
        if current_time - self.last_gesture_time < self.gesture_cooldown:
            return
        
        print(f"🎯 Жест распознан: {gesture}")
        
        if gesture == "rock":
            print("🤘 РОК! Открываю Spotify приложение...")
            self.open_spotify_app()
            self.last_gesture_time = current_time
            
        elif gesture == "middle_finger":
            print("🖕 ФАК! ВЫКЛЮЧАЮ НОУТБУК ЧЕРЕЗ 1 СЕКУНДУ!!!")
            self.shutdown_computer()
            self.last_gesture_time = current_time
            
        elif gesture == "thumbs_up":
            print("👍 ЛАЙК! Открываю YouTube...")
            self.open_youtube()
            self.last_gesture_time = current_time
            
        elif gesture == "peace":
            print("✌️ Peace жест распознан!")
            # Можно добавить своё действие
            self.last_gesture_time = current_time
            
        elif gesture == "open_palm":
            print("✋ Открытая ладонь!")
            # Можно добавить своё действие
            
        elif gesture == "fist":
            print("✊ Кулак!")
            # Можно добавить своё действие
    
    def open_spotify_app(self):
        """Открывает приложение Spotify (не веб-версию)"""
        try:
            if self.os_type == "Windows":
                # Попытка запустить Spotify приложение на Windows
                try:
                    subprocess.Popen(["C:\\Users\\%USERNAME%\\AppData\\Roaming\\Spotify\\Spotify.exe"])
                except:
                    # Альтернативный способ через shell
                    os.system("start spotify:")
            elif self.os_type == "Darwin":  # macOS
                subprocess.Popen(["open", "-a", "Spotify"])
            elif self.os_type == "Linux":
                subprocess.Popen(["spotify"])
        except Exception as e:
            print(f"⚠️ Не удалось открыть Spotify приложение: {e}")
            print("Открываю веб-версию...")
            webbrowser.open("https://open.spotify.com")
    
    def open_youtube(self):
        """Открывает YouTube в браузере"""
        print("🎥 Открываю YouTube...")
        webbrowser.open("https://www.youtube.com")
    
    def shutdown_computer(self):
        """
        ВЫКЛЮЧАЕТ КОМПЬЮТЕР ЧЕРЕЗ 1 СЕКУНДУ!
        ОСТОРОЖНО: Это реально выключит ноутбук!
        """
        print("\n" + "="*50)
        print("⚠️  ВНИМАНИЕ! КОМПЬЮТЕР БУДЕТ ВЫКЛЮЧЕН ЧЕРЕЗ 1 СЕК!")
        print("="*50 + "\n")
        
        try:
            if self.os_type == "Windows":
                # Windows: выключение через 1 секунду
                os.system("shutdown /s /t 1")
                print("💀 Windows: Выключение инициировано!")
                
            elif self.os_type == "Darwin":  # macOS
                # macOS: выключение через 1 секунду
                os.system("sudo shutdown -h +0.016")  # ~1 секунда
                print("💀 macOS: Выключение инициировано!")
                
            elif self.os_type == "Linux":
                # Linux: выключение через 1 секунду
                os.system("shutdown -h +0.016")
                print("💀 Linux: Выключение инициировано!")
                
        except Exception as e:
            print(f"❌ Ошибка при выключении: {e}")
            print("💡 Возможно нужны права администратора")
    
    def run(self):
        """Основной цикл программы"""
        cap = cv2.VideoCapture(0)
        
        # Устанавливаем разрешение камеры
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("🚀 Gesture Controller запущен!")
        print("="*60)
        print("⚠️  ВНИМАНИЕ! СРЕДНИЙ ПАЛЕЦ = ВЫКЛЮЧЕНИЕ НОУТБУКА!")
        print("="*60)
        print("\nЖесты:")
        print("  🤘 РОК (указательный + мизинец) → Открыть Spotify")
        print("  👍 ЛАЙК (большой палец вверх) → Открыть YouTube")
        print("  🖕 ФАК (средний палец) → ⚠️  ВЫКЛЮЧИТЬ НОУТБУК!")
        print("  ✌️  Peace (указательный + средний) → (пока ничего)")
        print("  ☝️  Указательный палец → (пока ничего)")
        print("\n⚠️  ОСТОРОЖНО: Средний палец реально выключит компьютер!")
        print("Нажмите 'q' для выхода\n")
        
        # Создаем окно с нужным размером
        cv2.namedWindow('Gesture Controller', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Gesture Controller', 1240, 700)
        
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                print("Не удалось получить кадр с камеры")
                break
            
            # Отзеркаливаем изображение для естественности
            frame = cv2.flip(frame, 1)
            
            # Конвертируем BGR в RGB для MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Обработка изображения
            results = self.hands.process(rgb_frame)
            
            # Если рука обнаружена
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Рисуем landmarks на кадре (КРУПНЕЕ)
                    self.mp_draw.draw_landmarks(
                        frame, 
                        hand_landmarks, 
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=3, circle_radius=4),
                        self.mp_draw.DrawingSpec(color=(255, 0, 255), thickness=3)
                    )
                    
                    # Определяем жест
                    fingers = self.count_fingers(hand_landmarks)
                    gesture = self.detect_gesture(fingers)
                    
                    # Получаем размеры кадра
                    h, w, _ = frame.shape
                    
                    # Отображаем паттерн пальцев (для отладки)
                    binary = ''.join(map(str, fingers))
                    cv2.putText(
                        frame, 
                        f"Pattern: {binary}", 
                        (10, h - 20), 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        0.8, 
                        (255, 255, 0), 
                        2
                    )
                    
                    # Отображаем информацию о жесте КРУПНО
                    if gesture == "middle_finger":
                        color = (0, 0, 255)  # Красный для фака
                        text = f"Gesture: {gesture.upper()} (FAK!)"
                    elif gesture == "unknown":
                        color = (128, 128, 128)  # Серый
                        text = f"Gesture: {gesture}"
                    else:
                        color = (0, 255, 0)  # Зелёный
                        text = f"Gesture: {gesture.upper()}"
                    
                    cv2.putText(
                        frame, 
                        text, 
                        (10, 70), 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        1.5,  # Увеличил размер текста
                        color, 
                        3
                    )
                    
                    # Выполняем действие
                    if gesture != "unknown":
                        self.execute_action(gesture)
            else:
                # Если рука не найдена
                cv2.putText(
                    frame, 
                    "No hand detected - show your hand!", 
                    (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    1.2, 
                    (0, 0, 255), 
                    2
                )
            
            # Показываем кадр
            cv2.imshow('Gesture Controller', frame)
            
            # Выход по нажатию 'q'
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
        
        # Освобождаем ресурсы
        cap.release()
        cv2.destroyAllWindows()
        self.hands.close()

if __name__ == "__main__":
    controller = GestureController()
    controller.run()