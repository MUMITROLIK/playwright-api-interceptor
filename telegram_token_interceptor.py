#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram WebApp Token Interceptor

Скрипт для автоматического получения токенов авторизации из Telegram WebApp.
Работает с MRKT, Portals и другими ботами.
"""

from playwright.sync_api import sync_playwright
import json
import sys
import io
import time
import os

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Путь к папке с данными браузера (создастся автоматически)
BROWSER_DATA_DIR = os.path.join(os.getcwd(), "browser_data")


def update_mrkt_token():
    """Получает токен MRKT через Telegram Web"""
    with sync_playwright() as p:
        print("Запускаем браузер...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            channel="chrome",
            headless=False
        )

        mrkt_token = None

        def capture_token(response):
            nonlocal mrkt_token
            if "api.tgmrkt.io/api/v1/auth" in response.url:
                try:
                    data = response.json()
                    token = data.get('token')
                    if token:
                        mrkt_token = token
                        print(f"Токен MRKT перехвачен: {token[:20]}...")
                except Exception as e:
                    print(f"Ошибка: {e}")

        page = context.new_page()
        page.on("response", capture_token)

        print("Открываем @mrkt...")
        page.goto("https://web.telegram.org/k/#@mrkt")
        page.wait_for_timeout(6000)

        print("Нажимаем Open...")
        page.locator(".new-message-bot-commands").get_by_text("Open", exact=True).click()
        page.wait_for_timeout(3000)

        try:
            launch = page.get_by_role("button", name="Launch")
            if launch.is_visible(timeout=3000):
                launch.click()
        except:
            pass

        print("Ждём авторизации...")
        page.wait_for_timeout(10000)

        context.close()

        if mrkt_token:
            print("Токен получен!")
            try:
                with open("config.json", "r", encoding="utf-8") as f:
                    config = json.load(f)
            except FileNotFoundError:
                config = {}

            config["mrkt_token"] = mrkt_token
            with open("config.json", "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            print("Сохранено в config.json")
            return mrkt_token
        else:
            print("Токен не перехвачен")
            return None


def update_portals_token():
    """Получает токен Portals через Telegram Web"""
    with sync_playwright() as p:
        print("Запускаем браузер...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR,
            channel="chrome",
            headless=False
        )
        
        token = None
        page = context.new_page()
        
        def capture_token(request):
            nonlocal token
            if "portal-market.com/api/users/auth" in request.url:
                token = request.headers.get("authorization")
                print(f"Токен Portals перехвачен: {token[:50]}...")
        
        page.on("request", capture_token)
        
        print("Открываем Telegram Web...")
        page.goto("https://web.telegram.org/k/")
        page.wait_for_timeout(5000)
        
        print("Ищем @portals...")
        page.get_by_placeholder(" ").click()
        page.get_by_placeholder(" ").fill("@portals")
        page.wait_for_timeout(2000)
        page.get_by_text("@portalsPortals Market").click()
        page.wait_for_timeout(2000)
        
        print("Нажимаем кнопку Market...")
        page.locator(".new-message-bot-commands-view").get_by_text("Market", exact=True).click()
        page.wait_for_timeout(5000)
        
        print("Ждём загрузки WebApp...")
        page.wait_for_timeout(3000)
        
        if token:
            print(f"Токен получен: {token[:50]}...")
            
            try:
                with open("config.json", "r", encoding="utf-8") as f:
                    config = json.load(f)
            except FileNotFoundError:
                config = {}
            
            config["portals_token"] = token
            
            with open("config.json", "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("Сохранено в config.json")
        else:
            print("Токен не перехвачен")
        
        context.close()
        
        return token


def update_all_tokens():
    """Обновляет все токены последовательно"""
    print("=" * 60)
    print("Перехват токенов Telegram WebApp")
    print("=" * 60)
    
    tokens = {}
    
    print("\n[1/2] MRKT...")
    mrkt_token = update_mrkt_token()
    if mrkt_token:
        tokens['mrkt'] = mrkt_token
    
    time.sleep(2)
    
    print("\n[2/2] Portals...")
    portals_token = update_portals_token()
    if portals_token:
        tokens['portals'] = portals_token
    
    print("\n" + "=" * 60)
    print(f"Готово! Перехвачено токенов: {len(tokens)}")
    print("=" * 60)
    
    return tokens


if __name__ == "__main__":
    if len(sys.argv) > 1:
        platform = sys.argv[1].lower()
        
        if platform == "mrkt":
            update_mrkt_token()
        elif platform == "portals":
            update_portals_token()
        else:
            print(f"Неизвестная платформа: {platform}")
            print("Доступные: mrkt, portals")
    else:
        update_all_tokens()
