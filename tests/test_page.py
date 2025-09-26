import sys
import tempfile
import shutil
from pathlib import Path
from typing import Optional

import pytest
from selenium import webdriver
from selenium.common.exceptions import (
    ElementNotInteractableException,
    TimeoutException,
    WebDriverException
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webelement import WebElement

root_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root_dir))

from config.logging import setup_logging

logger = setup_logging()


# 常量配置
class TestConfig:
    """测试配置常量"""
    DEFAULT_TIMEOUT = 20
    CLICK_TIMEOUT = 10
    PAGE_LOAD_TIMEOUT = 30
    WINDOW_SIZE = "1920,1080"
    TEST_URL = "https://cloudstudio.net/home"

    # 选择器配置
    LOGIN_SELECTORS = [
        "//button[.//span[contains(@class, 't-button__text') and contains(text(), '登录')]]",
        "//button[.//span[contains(text(), '登录')]]",
        # ".login-btn"
    ]

    LOADING_SELECTORS = [
        "div[class*='loading']",
        # ".loading",
        # ".spinner"
    ]


def get_default_chrome_options() -> webdriver.ChromeOptions:
    """
    获取默认的Chrome选项配置
    :return: 配置好的Chrome选项
    """
    options = webdriver.ChromeOptions()

    # 核心稳定性参数
    options.add_argument('--headless=new')
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-allow-origins=*")

    # 性能优化参数
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-application-cache")
    options.add_argument(f"--window-size={TestConfig.WINDOW_SIZE}")

    # 页面加载策略
    options.page_load_strategy = 'normal'

    # # 禁用图片加载以提高速度
    # prefs = {
    #     "profile.managed_default_content_settings.images": 2,
    #     "profile.default_content_setting_values.notifications": 2
    # }
    # options.add_experimental_option("prefs", prefs)

    return options


def get_default_firefox_options() -> webdriver.FirefoxOptions:
    """
    获取默认的Firefox选项配置
    :return: 配置好的Firefox选项
    """
    options = webdriver.FirefoxOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.page_load_strategy = 'normal'

    return options


def choose_driver(browser_name: str, user_data_dir: Optional[str] = None) -> webdriver.Remote:
    """
    根据浏览器名称选择并创建WebDriver实例
    :param browser_name: 浏览器名称 ('chrome' 或 'firefox')
    :param user_data_dir: 用户数据目录路径
    :return: WebDriver实例
    :raises: ValueError 如果浏览器名称不被支持
    :raises: WebDriverException WebDriver创建失败
    """
    try:
        if browser_name.lower() == 'chrome':
            options = get_default_chrome_options()
            if user_data_dir:
                options.add_argument(f"--user-data-dir={user_data_dir}")
            driver = webdriver.Chrome(options=options)
        elif browser_name.lower() == 'firefox':
            options = get_default_firefox_options()
            driver = webdriver.Firefox(options=options)
        else:
            raise ValueError(f"不支持的浏览器: {browser_name}. 支持的浏览器: chrome, firefox")

        driver.set_page_load_timeout(TestConfig.PAGE_LOAD_TIMEOUT)
        logger.info(f"成功创建 {browser_name} WebDriver实例")
        return driver

    except Exception as e:
        logger.error(f"创建 {browser_name} WebDriver失败: {e}")
        raise WebDriverException(f"WebDriver创建失败: {e}")


def wait_for_loading_to_disappear(driver: webdriver.Remote, timeout: int = TestConfig.DEFAULT_TIMEOUT) -> bool:
    """
    等待页面加载遮罩层消失
    :param driver: WebDriver实例
    :param timeout: 超时时间(秒)
    :return: 是否成功等待到加载完成，True表示加载完成，False表示超时
    """
    for selector in TestConfig.LOADING_SELECTORS:
        try:
            WebDriverWait(driver, timeout).until_not(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            logger.info(f"加载遮罩层已消失 (选择器: {selector})")
            return True
        except TimeoutException:
            continue

    logger.warning(f"等待加载遮罩层消失超时 ({timeout}秒)，继续执行")
    return False


def find_element_with_multiple_selectors(
        driver: webdriver.Remote,
        selectors: list,
        timeout: int = TestConfig.CLICK_TIMEOUT
) -> Optional[WebElement]:
    """
    使用多个选择器尝试查找元素
    :param driver: WebDriver实例
    :param selectors: 选择器列表
    :param timeout: 超时时间(秒)
    :return: 找到的元素，如果都没找到则返回None
    """
    for selector in selectors:
        try:
            if selector.startswith("//"):
                element = WebDriverWait(driver, timeout).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
            else:
                element = WebDriverWait(driver, timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
            logger.info(f"成功找到元素，使用选择器: {selector}")
            return element
        except TimeoutException:
            logger.debug(f"选择器未找到元素: {selector}")
            continue

    logger.warning("所有选择器都未能找到目标元素")
    return None


def safe_click_element(driver: webdriver.Remote, element: WebElement, timeout: int = TestConfig.CLICK_TIMEOUT) -> bool:
    """
    安全地点击元素，包含可点击性检查
    :param driver: WebDriver实例
    :param element: 要点击的元素
    :param timeout: 等待元素可点击的超时时间(秒)
    :return: 是否成功点击
    """
    try:
        WebDriverWait(driver, timeout).until(EC.element_to_be_clickable(element))

        # 滚动到元素可见
        driver.execute_script("arguments[0].scrollIntoView(true);", element)

        element.click()
        logger.info("元素点击成功")
        return True

    except (TimeoutException, ElementNotInteractableException) as e:
        logger.error(f"元素点击失败: {e}")
        return False


@pytest.fixture(scope="function")
def driver():
    """
    创建WebDriver实例的pytest fixture
    :yield: WebDriver实例
    """
    user_data_dir = tempfile.mkdtemp(prefix="selenium_test_")
    driver_instance = None

    try:
        logger.info("正在初始化WebDriver...")
        driver_instance = choose_driver('chrome', user_data_dir)
        logger.info("WebDriver初始化成功")
        yield driver_instance

    except Exception as e:
        logger.error(f"WebDriver初始化失败: {e}")
        pytest.fail(f"WebDriver初始化失败: {e}")

    finally:
        # 清理WebDriver
        if driver_instance is not None:
            try:
                driver_instance.quit()
                logger.info("WebDriver已成功退出")
            except Exception as e:
                logger.warning(f"WebDriver退出时发生错误: {e}")
        else:
            logger.warning("WebDriver实例为空，跳过退出操作")

        try:
            shutil.rmtree(user_data_dir, ignore_errors=True)
            logger.info(f"临时用户数据目录已清理: {user_data_dir}")
        except Exception as e:
            logger.warning(f"清理临时目录失败: {e}")


def wait_for_page_ready(driver: webdriver.Remote, timeout: int = TestConfig.DEFAULT_TIMEOUT) -> bool:
    """
    等待页面完全加载就绪
    :param driver: WebDriver实例
    :param timeout: 超时时间(秒)
    :return: 是否成功等待到页面就绪
    """
    try:
        WebDriverWait(driver, timeout).until(lambda d: d.title.strip() != "")

        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

        logger.info("页面加载完成")
        return True

    except TimeoutException:
        logger.warning(f"页面加载超时 ({timeout}秒)")
        return False


def test_page_load_strategy_normal(driver):
    """
    测试页面正常加载策略和登录按钮交互
    :param driver: WebDriver实例 (来自fixture)
    """
    logger.info("开始执行页面加载测试...")

    try:
        logger.info(f"正在访问页面: {TestConfig.TEST_URL}")
        driver.get(TestConfig.TEST_URL)

        page_ready = wait_for_page_ready(driver, TestConfig.DEFAULT_TIMEOUT)
        assert page_ready, "页面加载超时"

        title = driver.title.strip()
        logger.info(f"页面标题: '{title}'")
        assert title != "", "页面标题不应为空"
        assert len(title) > 0, "页面标题长度应大于0"

        logger.info("等待页面加载完成...")
        wait_for_loading_to_disappear(driver)

        logger.info("正在查找登录按钮...")
        login_button = find_element_with_multiple_selectors(
            driver,
            TestConfig.LOGIN_SELECTORS,
            TestConfig.CLICK_TIMEOUT
        )

        assert login_button is not None, f"未找到登录按钮。尝试的选择器: {TestConfig.LOGIN_SELECTORS}"

        button_text = login_button.text.strip()
        logger.info(f"找到登录按钮，文本: '{button_text}'")
        assert button_text, "登录按钮文本不应为空"

        logger.info("正在点击登录按钮...")
        click_success = safe_click_element(driver, login_button)
        assert click_success, "登录按钮点击失败"

        # 后续添加更多的验证逻辑
        logger.info("验证点击后的页面状态...")

        logger.info("页面加载测试完成")

    except Exception as e:
        logger.error(f"测试执行过程中发生未预期的错误: {e}")
        pytest.fail(f"测试执行失败: {e}")


def test_page_elements_visibility(driver):
    """
    测试页面关键元素的可见性
    :param driver: WebDriver实例 (来自fixture)
    """
    logger.info("开始执行页面元素可见性测试...")

    try:
        driver.get(TestConfig.TEST_URL)
        wait_for_page_ready(driver)
        wait_for_loading_to_disappear(driver)

        body = WebDriverWait(driver, TestConfig.CLICK_TIMEOUT).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        assert body.is_displayed(), "页面body元素应该可见"

        login_button = find_element_with_multiple_selectors(
            driver,
            TestConfig.LOGIN_SELECTORS
        )

        if login_button:
            assert login_button.is_displayed(), "登录按钮应该可见"
            logger.info("登录按钮可见性验证通过")
        else:
            logger.warning("未找到登录按钮，跳过可见性检查")

        logger.info("页面元素可见性测试完成")

    except Exception as e:
        logger.error(f"页面元素可见性测试失败: {e}")
        pytest.fail(f"页面元素可见性测试失败: {e}")
