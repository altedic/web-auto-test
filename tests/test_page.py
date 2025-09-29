"""
页面测试模块
包含页面加载和交互的测试用例
"""
import sys
from pathlib import Path

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 添加项目根目录到 Python 路径
root_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root_dir))

from config.logging import get_logger
from lib.config import TestConfig
from lib.page_operations import PageOperations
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

        page_operations = PageOperations(driver)
        page_ready = page_operations.wait_for_page_ready(TestConfig.DEFAULT_TIMEOUT)
        assert page_ready, "页面加载超时"

        page_operations.verify_page_title()

        logger.info("等待页面加载完成...")
        page_operations.wait_for_loading_to_disappear()

        logger.info("正在查找登录按钮...")
        login_button = page_operations.find_element_with_multiple_selectors(
            TestConfig.LOGIN_SELECTORS,
            TestConfig.CLICK_TIMEOUT
        )
        assert login_button is not None, f"未找到登录按钮。尝试的选择器: {TestConfig.LOGIN_SELECTORS}"

        button_text = login_button.text.strip()
        logger.info(f"找到登录按钮，文本: '{button_text}'")
        assert button_text, "登录按钮文本不应为空"

        logger.info("正在点击登录按钮...")
        click_success = page_operations.safe_click_element(login_button)
        assert click_success, "登录按钮点击失败"

        original_window = driver.current_window_handle
        logger.info("保存原始窗口句柄")

        # 新增：等待iframe出现并处理GitHub登录按钮
        github_clicked = page_operations.handle_github_login_in_iframes()
        if not github_clicked:
            logger.info("未找到GitHub登录按钮，结束流程")
            assert False, "未找到GitHub登录按钮"
        else:
            page_operations.switch_to_new_window_and_verify('Sign in to GitHub')

            page_operations.fill_github_login_form()

            # 操作完成后可以切换回原始窗口
            driver.switch_to.window(original_window)
            logger.info("已切换回原始窗口")
            current_url = driver.current_url
            logger.info(f"当前页面URL: {current_url}")
            # assert current_url== 'https://cloudstudio.net/home', "未正确返回到home页面"   # 后续会更改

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
        page_operations = PageOperations(driver)
        driver.get(TestConfig.TEST_URL)
        page_operations.wait_for_page_ready()
        page_operations.wait_for_loading_to_disappear()

        body = WebDriverWait(driver, TestConfig.CLICK_TIMEOUT).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        assert body.is_displayed(), "页面body元素应该可见"

        # 检查登录按钮可见性
        login_button_visible = page_operations.check_element_visibility(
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
