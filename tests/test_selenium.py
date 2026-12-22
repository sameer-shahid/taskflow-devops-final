"""
Selenium automated tests for TaskFlow 3-tier application.
CSC418 DevOps Final Term Lab

Minimum required cases:
  1. Verify homepage loads
  2. Validate add-task form behavior
  3. Check frontend-to-backend API / health response

Usage:
  pip install selenium
  python tests/test_selenium.py http://localhost
"""

import json
import sys
import time
import urllib.request

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"
HEADLESS = True

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

pass_count = 0
fail_count = 0


def passed(name):
    global pass_count
    pass_count += 1
    print(f"  {GREEN}✓ PASS{RESET}  {name}")


def failed(name, reason=""):
    global fail_count
    fail_count += 1
    print(f"  {RED}✗ FAIL{RESET}  {name}" + (f"  →  {reason}" if reason else ""))


def section(title):
    print(f"\n{YELLOW}{'─' * 50}{RESET}")
    print(f"{YELLOW}  {title}{RESET}")
    print(f"{YELLOW}{'─' * 50}{RESET}")


def get_driver():
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    return webdriver.Chrome(options=options)


def run_tests():
    print(f"\n{'═' * 50}")
    print("  TaskFlow Selenium Test Suite")
    print(f"  Target URL: {BASE_URL}")
    print(f"{'═' * 50}")

    section("Test 1 – Homepage loads")
    driver = get_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(BASE_URL)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))

        if "TaskFlow" in driver.title:
            passed(f"Page title contains 'TaskFlow' (got: '{driver.title}')")
        else:
            failed("Page title check", driver.title)

        heading = driver.find_element(By.TAG_NAME, "h1")
        if "TaskFlow" in heading.text:
            passed(f"Homepage heading found: '{heading.text}'")
        else:
            failed("Homepage heading text", heading.text)

        section("Test 2 – Add task form behavior")
        title_input = driver.find_element(By.ID, "taskTitle")
        desc_input = driver.find_element(By.ID, "taskDesc")
        add_btn = driver.find_element(By.ID, "addBtn")
        passed("Task form fields and Add Task button are present")

        test_title = f"Selenium Final Task {int(time.time())}"
        test_desc = "Created by automated Selenium test"
        title_input.clear()
        title_input.send_keys(test_title)
        desc_input.clear()
        desc_input.send_keys(test_desc)
        add_btn.click()

        wait.until(EC.presence_of_element_located((By.XPATH, f"//*[contains(text(), '{test_title}')]")))
        page_source = driver.page_source
        if test_title in page_source:
            passed(f"New task '{test_title}' appears in the list")
        else:
            failed("Created task not found in page")

        if test_desc in page_source:
            passed("Task description is visible after form submit")
        else:
            failed("Task description not found after submit")

        section("Test 3 – Frontend to backend API response")
        try:
            with urllib.request.urlopen(f"{BASE_URL}/health", timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if resp.status == 200 and data.get("status") == "healthy" and data.get("db") == "connected":
                    passed("GET /health returns healthy backend and connected database")
                else:
                    failed("Health endpoint check", str(data))
        except Exception as exc:
            failed("Health endpoint check", str(exc))

        try:
            with urllib.request.urlopen(f"{BASE_URL}/api/tasks", timeout=10) as resp:
                tasks = json.loads(resp.read().decode("utf-8"))
                if resp.status == 200 and isinstance(tasks, list) and any(task.get("title") == test_title for task in tasks):
                    passed("GET /api/tasks returns the task created through the frontend")
                else:
                    failed("API task list check", str(tasks))
        except Exception as exc:
            failed("API task list check", str(exc))

        section("Test 4 – Toggle and navigation behavior")
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "a.checkbox")
        if checkboxes:
            checkboxes[0].click()
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".task-item.completed")))
            passed("Toggling a task marks it completed")
        else:
            failed("No checkbox elements found")

        stats = driver.find_elements(By.CSS_SELECTOR, ".stat-num")
        if len(stats) >= 3:
            passed(f"Stats cards update: Total={stats[0].text}, Done={stats[1].text}, Pending={stats[2].text}")
        else:
            failed("Stats cards not found")

    finally:
        driver.quit()

    total = pass_count + fail_count
    print(f"\n{'═' * 50}")
    print(f"  RESULTS: {GREEN}{pass_count} passed{RESET}  |  {RED}{fail_count} failed{RESET}  |  {total} total")
    print(f"{'═' * 50}\n")

    if fail_count == 0:
        print(f"  {GREEN}All tests passed! ✓{RESET}\n")
        sys.exit(0)

    print(f"  {RED}{fail_count} test(s) failed.{RESET}\n")
    sys.exit(1)


if __name__ == "__main__":
    run_tests()
