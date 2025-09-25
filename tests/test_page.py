import tempfile
from datetime import datetime
import pytest
from selenium import webdriver
from selenium.common import NoSuchElementException, ElementNotInteractableException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import logging


# 配置日志
def setup_logging():
    log_dir = os.path.join(os.path.dirname(__file__), "../logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger()


logger = setup_logging()


def get_default_chrome_options():
    options = webdriver.ChromeOptions()
    # 核心修复参数
    options.add_argument('--headless=new')
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-allow-origins=*")

    # 可选稳定性参数
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-application-cache")
    options.add_argument("--window-size=1920,1080")

    options.page_load_strategy = 'normal'
    return options


def choose_driver(browser_name, user_data_dir=None):
    if browser_name == 'chrome':
        options = get_default_chrome_options()
        if user_data_dir:
            options.add_argument(f"--user-data-dir={user_data_dir}")
        return webdriver.Chrome(options=options)
    elif browser_name == 'firefox':
        options = webdriver.FirefoxOptions()
        options.add_argument("--no-sandbox")
        options.page_load_strategy = 'normal'
        return webdriver.Firefox(options=options)
    else:
        raise ValueError(f"Unknown browser name: {browser_name}")


def wait_for_loading_to_disappear(driver, timeout=20):
    """等待加载遮罩层消失"""
    try:
        WebDriverWait(driver, timeout).until_not(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='loading']"))
        )
        logger.info("加载遮罩层已消失")
    except TimeoutException:
        logger.warning("等待加载遮罩层消失超时，继续执行")


@pytest.fixture
def driver():
    # 为每个测试实例创建唯一的用户数据目录[1](@ref)
    user_data_dir = tempfile.mkdtemp()

    # 预先将driver变量初始化为None，防止UnboundLocalError[7,8](@ref)
    driver = None

    try:
        # 尝试创建并启动浏览器驱动
        driver = choose_driver('chrome', user_data_dir)
        yield driver  # 将driver实例提供给测试函数

    except Exception as e:
        # 可选：记录创建driver时发生的异常
        logger.error(f"创建WebDriver时发生错误: {e}")
        # 由于driver创建失败，这里可以选择让 pytest 测试失败，或者重新抛出异常
        pytest.fail(f"WebDriver初始化失败: {e}")
    finally:
        # 关键：只有在driver被成功创建后（即不为None时）才调用quit()方法[6](@ref)
        if driver is not None:
            driver.quit()
            logger.info("浏览器驱动已退出。")
        else:
            logger.warning("未成功创建浏览器驱动，无需执行退出操作。")

        # 清理临时目录（可选，但建议）
        import shutil
        shutil.rmtree(user_data_dir, ignore_errors=True)
        logger.info(f"临时用户数据目录已清理: {user_data_dir}")


# 你的测试函数保持不变
def test_page_load_strategy_normal(driver):
    logger.info("正在访问页面...")
    driver.get('https://cloudstudio.net/home')

    WebDriverWait(driver, 20).until(lambda d: d.title != "")
    title = driver.title
    logger.info(f"页面标题: {title}")
    assert title != "", "页面标题不应为空"

    wait_for_loading_to_disappear(driver)
    time.sleep(2)

    logger.info("正在查找登录按钮...")
    login_selectors = [
        "//button[.//span[contains(@class, 't-button__text') and contains(text(), '登录')]]",
        "//button[.//span[contains(text(), '登录')]]",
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
            logger.info(f"找到登录按钮，使用选择器: {selector}")
            break
        except TimeoutException:
            continue

    assert button_login is not None, "未找到登录按钮"
    logger.info(f"登录按钮文本: {button_login.text}")

    WebDriverWait(driver, 10).until(EC.element_to_be_clickable(button_login))
    button_login.click()
    time.sleep(2)
    logger.info("登录按钮点击成功")