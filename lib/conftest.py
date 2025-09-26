"""
pytest配置文件
用于配置pytest的全局设置和fixture
"""

from config.logging import setup_logging, cleanup_old_logs


def pytest_configure(config):
    """
    pytest配置钩子，在测试会话开始前调用
    """
    # 清理旧日志文件（保留7天）
    cleanup_old_logs(keep_days=7)

    # 初始化日志系统
    setup_logging()


def pytest_session_start(session):
    """
    测试会话开始时调用
    """
    from config.logging import get_logger
    logger = get_logger('pytest_session')
    logger.info("pytest测试会话开始")


def pytest_session_finish(session, exitstatus):
    """
    测试会话结束时调用
    """
    from config.logging import get_logger
    logger = get_logger('pytest_session')
    logger.info(f"pytest测试会话结束，退出状态: {exitstatus}")
    logger.info("=" * 60)
