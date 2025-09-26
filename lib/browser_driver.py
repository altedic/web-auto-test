"""
浏览器驱动模块
包含WebDriver创建和配置相关函数
"""

from typing import Optional
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from .config import TestConfig, BrowserConfig


def get_default_chrome_options() -> webdriver.ChromeOptions:
    """
    获取默认的Chrome选项配置
    :return: 配置好的Chrome选项
    """
    options = webdriver.ChromeOptions()

    for arg in BrowserConfig.CHROME_ARGS:
        options.add_argument(arg)

    options.add_argument(f"--window-size={TestConfig.WINDOW_SIZE}")

    options.page_load_strategy = 'normal'

    options.add_experimental_option("prefs", BrowserConfig.CHROME_PREFS)

    return options


def get_default_firefox_options() -> webdriver.FirefoxOptions:
    """
    获取默认的Firefox选项配置
    :return: 配置好的Firefox选项
    """
    options = webdriver.FirefoxOptions()

    for arg in BrowserConfig.FIREFOX_ARGS:
        options.add_argument(arg)

    options.page_load_strategy = 'normal'

    return options


def choose_driver(browser_name: str, user_data_dir: Optional[str] = None) -> webdriver.Remote:
    """
    根据浏览器名称选择并创建WebDriver实例
    :param browser_name: 浏览器名称 (chrome/firefox)
    :param user_data_dir: 用户数据目录路径
    :return: WebDriver实例
    :raises: ValueError 不支持的浏览器名称
    :raises: WebDriverException WebDriver创建失败
    :raises: Exception 其他未知错误
    """
    global driver
    from config.logging import get_logger
    logger = get_logger('browser_driver')

    try:
        browser_name = browser_name.lower()

        if browser_name not in BrowserConfig.SUPPORTED_BROWSERS:
            raise ValueError(f"不支持的浏览器: {browser_name}. 支持的浏览器: {BrowserConfig.SUPPORTED_BROWSERS}")

        if browser_name == 'chrome':
            options = get_default_chrome_options()
            if user_data_dir:
                options.add_argument(f"--user-data-dir={user_data_dir}")
            driver = webdriver.Chrome(options=options)
        elif browser_name == 'firefox':
            options = get_default_firefox_options()
            driver = webdriver.Firefox(options=options)

        # 设置页面加载超时
        driver.set_page_load_timeout(TestConfig.PAGE_LOAD_TIMEOUT)
        logger.info(f"成功创建 {browser_name} WebDriver实例")
        return driver

    except Exception as e:
        logger.error(f"创建 {browser_name} WebDriver失败: {e}")
        raise WebDriverException(f"WebDriver创建失败: {e}")
