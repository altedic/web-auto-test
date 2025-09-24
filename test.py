from selenium import webdriver
from selenium.common import NoSuchElementException, ElementNotInteractableException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def get_default_chrome_options():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    # options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--disable-blink-features=AutomationControlled")
    # options.add_experimental_option("excludeSwitches", ["enable-automation"])
    # options.add_experimental_option('useAutomationExtension', False)
    # options.add_argument("--headless=new")
    options.page_load_strategy = 'normal'
    return options


def get_default_firefox_options():
    options = webdriver.FirefoxOptions()
    options.add_argument("--no-sandbox")
    options.page_load_strategy = 'normal'
    return options


def get_default_edge_options():
    options = webdriver.EdgeOptions()
    options.add_argument("--no-sandbox")
    options.page_load_strategy = 'normal'
    return options


def choose_driver(browser_name):
    if browser_name == 'chrome':
        return webdriver.Chrome(options=get_default_chrome_options())
    elif browser_name == 'firefox':
        return webdriver.Firefox(options=get_default_firefox_options())
    else:
        raise ValueError(f"Unknown browser name: {browser_name}")


def wait_for_loading_to_disappear(driver, timeout=20):
    """等待加载遮罩层消失"""
    try:
        WebDriverWait(driver, timeout).until_not(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='loading']"))
        )
        print("加载遮罩层已消失")
    except TimeoutException:
        print("等待加载遮罩层消失超时，继续执行")


def test_page_load_strategy_normal():
    driver = choose_driver('chrome')

    try:
        print("正在访问页面...")
        driver.get('https://cloudstudio.net/home')

        WebDriverWait(driver, 20).until(lambda d: d.title != "")
        title = driver.title
        print(f"页面标题: {title}")

        wait_for_loading_to_disappear(driver)

        # 额外等待确保页面完全加载
        time.sleep(2)

        print("正在查找登录按钮...")

        # 使用灵活的选择器策略
        login_selectors = [
            "//button[.//span[contains(@class, 't-button__text') and contains(text(), '登录')]]",
            "//button[.//span[contains(text(), '登录')]]",
            # "button[class*='loginButton']"
        ]

        button_login = None
        for selector in login_selectors:
            try:
                if selector.startswith("//"):
                    button_login = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                else:
                    button_login = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                print(f"找到登录按钮，使用选择器: {selector}")
                break
            except TimeoutException:
                continue

        if button_login is None:
            print("未找到登录按钮")
            return

        print(f"登录按钮文本: {button_login.text}")

        WebDriverWait(driver, 10).until(EC.element_to_be_clickable(button_login))
        button_login.click()
        time.sleep(2)
        print("登录按钮点击成功")

    except Exception as e:
        print(f"执行过程中出现错误: {e}")
    finally:
        driver.quit()


if __name__ == '__main__':
    test_page_load_strategy_normal()
