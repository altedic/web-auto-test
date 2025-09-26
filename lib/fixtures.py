"""
pytest fixture模块
包含测试用的fixture定义
"""

import tempfile
import shutil
import pytest

from .browser_driver import choose_driver
from .config import BrowserConfig


@pytest.fixture(scope="function")
def driver():
    """
    创建WebDriver实例的pytest fixture
    :yield: WebDriver实例
    """
    from config.logging import get_logger
    logger = get_logger('fixtures')

    # 为每个测试实例创建唯一的用户数据目录
    user_data_dir = tempfile.mkdtemp(prefix="selenium_test_")
    driver_instance = None

    try:
        logger.info("正在初始化WebDriver...")
        driver_instance = choose_driver(BrowserConfig.DEFAULT_BROWSER, user_data_dir)
        logger.info("WebDriver初始化成功")
        yield driver_instance

    except Exception as e:
        logger.error(f"WebDriver初始化失败: {e}")
        pytest.fail(f"WebDriver初始化失败: {e}")

    finally:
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


@pytest.fixture(scope="function")
def firefox_driver():
    """
    创建Firefox WebDriver实例的pytest fixture
    :yield: Firefox WebDriver实例
    """
    from config.logging import get_logger
    logger = get_logger('fixtures')

    user_data_dir = tempfile.mkdtemp(prefix="selenium_firefox_test_")
    driver_instance = None

    try:
        logger.info("正在初始化Firefox WebDriver...")
        driver_instance = choose_driver('firefox', user_data_dir)
        logger.info("Firefox WebDriver初始化成功")
        yield driver_instance

    except Exception as e:
        logger.error(f"Firefox WebDriver初始化失败: {e}")
        pytest.fail(f"Firefox WebDriver初始化失败: {e}")

    finally:
        if driver_instance is not None:
            try:
                driver_instance.quit()
                logger.info("Firefox WebDriver已成功退出")
            except Exception as e:
                logger.warning(f"Firefox WebDriver退出时发生错误: {e}")

        try:
            shutil.rmtree(user_data_dir, ignore_errors=True)
            logger.info(f"Firefox临时用户数据目录已清理: {user_data_dir}")
        except Exception as e:
            logger.warning(f"清理Firefox临时目录失败: {e}")
