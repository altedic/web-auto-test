"""
页面操作模块
包含页面交互和元素操作相关函数
"""

from typing import Optional
import os
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, ElementNotInteractableException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webelement import WebElement
from dotenv import load_dotenv

from .config import TestConfig
from config.logging import get_logger

logger = get_logger('page_operations')


def wait_for_loading_to_disappear(driver: webdriver.Remote, timeout: int = TestConfig.DEFAULT_TIMEOUT) -> bool:
    """
    等待页面加载遮罩层消失
    :param driver: WebDriver实例
    :param timeout: 超时时间(秒)
    :return: 是否成功等待遮罩层消失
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
    :param timeout: 超时时间(秒)
    :return: 是否成功点击元素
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


def wait_for_page_ready(driver: webdriver.Remote, timeout: int = TestConfig.DEFAULT_TIMEOUT) -> bool:
    """
    等待页面完全加载就绪
    :param driver: WebDriver实例
    :param timeout: 超时时间(秒)
    :return: 页面是否就绪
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


def check_element_visibility(driver: webdriver.Remote, selectors: list,
                             timeout: int = TestConfig.CLICK_TIMEOUT) -> bool:
    """
    检查元素是否可见
    :param driver: WebDriver实例
    :param selectors: 选择器列表
    :param timeout: 超时时间(秒)
    :return: 元素是否可见
    """
    element = find_element_with_multiple_selectors(driver, selectors, timeout)
    if element:
        return element.is_displayed()
    return False


def handle_github_login_in_iframes(driver: webdriver.Remote) -> bool:
    """
    处理iframe中的GitHub登录按钮查找和点击
    :param driver: WebDriver实例
    :return: bool 是否成功点击GitHub按钮
    """

    github_clicked = False

    try:
        logger.info("等待iframe加载...")
        iframes = WebDriverWait(driver, TestConfig.DEFAULT_TIMEOUT).until(
            lambda d: d.find_elements(By.TAG_NAME, "iframe")
        )

        if not iframes:
            logger.info("未检测到任何iframe")
            return False

        logger.info(f"检测到 {len(iframes)} 个iframe，开始遍历查找GitHub登录按钮...")

        for i, iframe in enumerate(iframes):
            try:
                logger.info(f"正在检查第 {i + 1} 个iframe...")

                driver.switch_to.frame(iframe)

                github_button = find_element_with_multiple_selectors(
                    driver,
                    TestConfig.GITHUB_SELECTORS,
                    TestConfig.CLICK_TIMEOUT
                )

                if github_button is not None:
                    logger.info("在iframe中找到GitHub登录按钮，准备点击...")

                    click_success = safe_click_element(driver, github_button)
                    if click_success:
                        github_clicked = True
                        logger.info("成功点击GitHub登录按钮")
                        break
                    else:
                        logger.warning("GitHub按钮点击失败")

                driver.switch_to.default_content()

            except Exception as iframe_error:
                logger.warning(f"处理第 {i + 1} 个iframe时发生错误: {iframe_error}")
                driver.switch_to.default_content()
                continue

    except Exception as e:
        logger.error(f"处理iframe过程中发生错误: {e}")
        driver.switch_to.default_content()

    return github_clicked


def verify_page_title(driver: webdriver.Remote) -> bool:
    """
    验证页面标题是否非空且长度大于0
    :param driver: WebDriver实例
    :return: 标题是否有效
    """
    title = driver.title.strip()
    logger.info(f"页面标题: '{title}'")
    assert title != "", "页面标题不应为空"
    assert len(title) > 0, "页面标题长度应大于0"
    return True


def switch_to_new_window_and_verify(driver: webdriver.Remote, expected_title: str,
                                    timeout: int = TestConfig.DEFAULT_TIMEOUT) -> bool:
    """
    切换到新窗口并验证标题是否为预期值
    :param driver: WebDriver实例
    :param expected_title: 预期标题
    :param timeout: 超时时间(秒)
    :return: 是否成功切换并验证标题
    """
    try:
        all_handles = driver.window_handles
        logger.info(f"当前打开的窗口数: {len(all_handles)}")

        # 切换到最新打开的窗口（通常是最后一个句柄）
        driver.switch_to.window(driver.window_handles[-1])
        logger.info("已切换到新窗口")

        page_ready = wait_for_page_ready(driver, timeout)
        assert page_ready, "新窗口页面加载超时"

        wait = WebDriverWait(driver, 10)
        wait.until(
            lambda d: d.title.strip() != "", "页面标题加载超时，标题始终为空"
        )

        logger.info(f"新窗口标题: '{driver.title}'")
        assert expected_title in driver.title, f"新窗口标题应为 '{expected_title}'"
        return True

    except Exception as e:
        logger.error(f"切换窗口并验证标题时发生错误: {e}")
        return False


def fill_github_login_form(driver: webdriver.Remote) -> bool:
    """
    填写GitHub登录表单并提交
    :param driver: WebDriver实例
    :return: 是否成功填写并提交表单
    """
    try:
        wait = WebDriverWait(driver, 10)
        username_field = wait.until(EC.element_to_be_clickable((By.ID, "login_field")))
        password_field = wait.until(EC.element_to_be_clickable((By.ID, "password")))

        load_dotenv()

        username_field.send_keys(os.getenv('GITHUB_USERNAME'))
        password_field.send_keys(os.getenv('GITHUB_PASSWORD'))

        # 点击登录按钮
        login_button = driver.find_element(By.NAME, 'commit')
        login_button.click()
        logger.info("GitHub登录表单填写并提交成功")
        return True

    except Exception as e:
        logger.error(f"填写GitHub登录表单时发生错误: {e}")
        return False
