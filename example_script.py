#!/usr/bin/env python3
"""
Пример кастомного скрипта, который можно запускать жестом
Можно добавить в gesture_config.json:
{
    "your_gesture": {
        "action": "script",
        "target": "custom_scripts/example_script.py",
        "description": "Запустить кастомный скрипт"
    }
}
"""

import random
import webbrowser
from datetime import datetime

def main():
    print("🎉 Кастомный скрипт запущен!")
    print(f"⏰ Время: {datetime.now().strftime('%H:%M:%S')}")
    
    # Пример 1: Случайная мотивационная цитата
    quotes = [
        "Keep coding! 💻",
        "You're awesome! 🌟",
        "Believe in yourself! 💪",
        "Never give up! 🚀",
        "Stay curious! 🧠"
    ]
    print(f"💬 {random.choice(quotes)}")
    
    # Пример 2: Открыть случайный сайт
    sites = [
        "https://github.com/trending",
        "https://news.ycombinator.com",
        "https://dev.to",
        "https://stackoverflow.com"
    ]
    random_site = random.choice(sites)
    print(f"🌐 Открываю: {random_site}")
    webbrowser.open(random_site)

if __name__ == "__main__":
    main()
