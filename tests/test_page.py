"""
页面测试模块
包含页面加载和交互的测试用例
"""
import os
import sys
from pathlib import Path

import pytest
from dotenv import load_dotenv
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 添加项目根目录到 Python 路径
root_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root_dir))

from config.logging import get_logger
from lib.config import TestConfig
from lib.page_operations import (
    wait_for_loading_to_disappear,
    find_element_with_multiple_selectors,
    safe_click_element,
    wait_for_page_ready,
    check_element_visibility,
    handle_github_login_in_iframes
)
from lib.fixtures import driver

logger = get_logger('test_page')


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

        original_window = driver.current_window_handle
        logger.info("保存原始窗口句柄")

        # 新增：等待iframe出现并处理GitHub登录按钮
        github_clicked = handle_github_login_in_iframes(driver)

        if not github_clicked:
            logger.info("未找到GitHub登录按钮，结束流程")
        else:
            all_handles = driver.window_handles
            logger.info(f"当前打开的窗口数: {len(all_handles)}")

            # 切换到最新打开的窗口（通常是最后一个句柄）
            driver.switch_to.window(driver.window_handles[-1])
            logger.info("已切换到新窗口")

            page_ready = wait_for_page_ready(driver, TestConfig.DEFAULT_TIMEOUT)
            assert page_ready, "GitHub登录页面加载超时"

            wait = WebDriverWait(driver, 10)
            wait.until(
                lambda d: d.title.strip() != "", "页面标题加载超时，标题始终为空"
            )

            logger.info(f"新窗口标题: '{driver.title}'")
            assert 'Sign in to GitHub' in driver.title, "新窗口应为GitHub登录页面"

            username_field = wait.until(EC.element_to_be_clickable((By.ID, "login_field")))
            password_field = wait.until(EC.element_to_be_clickable((By.ID, "password")))

            load_dotenv()

            username_field.send_keys(os.getenv('GITHUB_USERNAME'))
            password_field.send_keys(os.getenv('GITHUB_PASSWORD'))

            # 点击登录按钮
            login_button = driver.find_element(By.NAME, 'commit')
            login_button.click()

            # 操作完成后可以切换回原始窗口
            driver.switch_to.window(original_window)
            logger.info("已切换回原始窗口")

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

        # 检查登录按钮可见性
        login_button_visible = check_element_visibility(
            driver,
            TestConfig.LOGIN_SELECTORS
        )

        if login_button_visible:
            logger.info("登录按钮可见性验证通过")
        else:
            logger.warning("登录按钮不可见或未找到")

        logger.info("页面元素可见性测试完成")

    except Exception as e:
        logger.error(f"页面元素可见性测试失败: {e}")
        pytest.fail(f"页面元素可见性测试失败: {e}")
