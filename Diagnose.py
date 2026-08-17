"""
Run this script to print the HTML structure of a JEE question page.
It will help us find the correct CSS selectors.
Usage: python diagnose_jee.py
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

# A known working JEE question URL from the logs
TEST_URL = "https://questions.examside.com/past-years/jee/question/pa-block-takes-t-time-to-slide-down-a-plane-inclined-at-jee-main-physics-units-and-measurements-ufqfv3uodqelkwpy"

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(TEST_URL)
print(f"Loaded: {TEST_URL}")
time.sleep(5)

# Try to click Check Answer button
try:
    btn = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Check Answer Button']")
    btn.click()
    time.sleep(2)
    print("Clicked Check Answer button")
except Exception as e:
    print(f"No Check Answer button: {e}")

# Print page title
print(f"\nPage title: {driver.title}")

# Print all class names on divs to understand structure
print("\n=== Key div classes (first 40) ===")
divs = driver.find_elements(By.TAG_NAME, "div")
seen = set()
count = 0
for div in divs:
    cls = div.get_attribute("class") or ""
    if cls and cls not in seen and len(cls) > 5:
        seen.add(cls)
        print(f"  [{count}] {cls[:120]}")
        count += 1
        if count >= 40:
            break

# Try to find question text with broad selectors
print("\n=== Trying broad question selectors ===")
broad_selectors = [
    "div.question",
    "div[class*='question']",
    "div[class*='Question']",
    "p.question",
    ".question-text",
    "div.xl\\:text-lg",
    "div[class*='text-lg']",
]
for sel in broad_selectors:
    try:
        els = driver.find_elements(By.CSS_SELECTOR, sel)
        if els:
            print(f"  FOUND '{sel}': {len(els)} elements")
            for el in els[:2]:
                print(f"    class='{el.get_attribute('class')}'")
                print(f"    text='{el.text[:80]}'")
        else:
            print(f"  not found: {sel}")
    except Exception as ex:
        print(f"  error on '{sel}': {ex}")

# Try to find options
print("\n=== Trying option selectors ===")
option_selectors = [
    "div.options",
    "div[class*='option']",
    "div[class*='Option']",
    "ul.options",
    "li[class*='option']",
]
for sel in option_selectors:
    try:
        els = driver.find_elements(By.CSS_SELECTOR, sel)
        if els:
            print(f"  FOUND '{sel}': {len(els)} elements")
            for el in els[:1]:
                print(f"    class='{el.get_attribute('class')}'")
                print(f"    text='{el.text[:100]}'")
        else:
            print(f"  not found: {sel}")
    except Exception as ex:
        print(f"  error: {ex}")

# Print outer HTML of main content area
print("\n=== Main content area HTML (first 3000 chars) ===")
try:
    main = driver.find_element(By.TAG_NAME, "main")
    html = main.get_attribute("outerHTML")[:3000]
    print(html)
except Exception as e:
    print(f"No <main> tag: {e}")
    body = driver.find_element(By.TAG_NAME, "body")
    print(body.get_attribute("outerHTML")[:3000])

driver.quit()
print("\nDone.")
