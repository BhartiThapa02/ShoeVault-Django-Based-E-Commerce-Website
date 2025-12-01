"""
Screenshot Helper Script for ShoeVault
This script helps capture screenshots of the application using Selenium.

Requirements:
    pip install selenium webdriver-manager pillow

Usage:
    python take_screenshots.py
"""

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    import time
    import os
    
    # Create screenshots directory if it doesn't exist
    os.makedirs('screenshots', exist_ok=True)
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--start-maximized')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    
    # Initialize driver
    print("Initializing browser...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    base_url = "http://127.0.0.1:8000"
    
    # Pages to screenshot
    pages = {
        'homepage': '/',
        'shop': '/shop/',
        'cart': '/cart/',
    }
    
    print("Taking screenshots...")
    for name, path in pages.items():
        try:
            url = f"{base_url}{path}"
            print(f"Capturing {name}...")
            driver.get(url)
            time.sleep(3)  # Wait for page to load
            
            # Take screenshot
            screenshot_path = f'screenshots/{name}.png'
            driver.save_screenshot(screenshot_path)
            print(f"✓ Saved: {screenshot_path}")
        except Exception as e:
            print(f"✗ Error capturing {name}: {e}")
    
    # Close browser
    driver.quit()
    print("\nScreenshots captured successfully!")
    print("Note: Admin panel and order confirmation screenshots need to be taken manually.")
    
except ImportError:
    print("Selenium is not installed. Install it with:")
    print("pip install selenium webdriver-manager")
    print("\nOr take screenshots manually using your browser's tools.")

