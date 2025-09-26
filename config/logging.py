import os
import logging
from datetime import datetime

# 全局变量存储日志实例和日志文件名
_logger_instance = None
_log_file_name = None


def setup_logging() -> logging.Logger:
    """
    设置日志配置（单例模式）
    确保整个测试会话只使用一个日志文件
    :return: 配置好的日志记录器
    """
    global _logger_instance, _log_file_name

    # 如果已经初始化过，直接返回现有实例
    if _logger_instance is not None:
        return _logger_instance

    # 创建日志目录
    log_dir = os.path.join(os.path.dirname(__file__), "../logs")
    os.makedirs(log_dir, exist_ok=True)

    if _log_file_name is None:
        _log_file_name = f"test_{datetime.now().strftime('%Y%m%d')}.log"

    log_file = os.path.join(log_dir, _log_file_name)

    # 确保日志目录可写
    if not os.access(log_dir, os.W_OK):
        raise PermissionError(f"日志目录 {log_dir} 不可写")

    # 使用根日志记录器，确保所有模块共享
    logger = logging.getLogger('test_framework')
    logger.setLevel(logging.INFO)

    # 如果已经有处理器，说明已经配置过，直接返回
    if logger.handlers:
        _logger_instance = logger
        return _logger_instance

    # 文件处理器
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] - %(message)s",
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)

    # 添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # 防止日志传播到根记录器（避免重复输出）
    logger.propagate = False

    # 记录日志系统启动信息
    logger.info("=" * 60)
    logger.info("测试框架日志系统启动")
    logger.info(f"日志文件: {log_file}")
    logger.info("=" * 60)

    _logger_instance = logger
    return _logger_instance


def get_logger(name: str = None) -> logging.Logger:
    """
    获取日志记录器实例
    :param name: 日志记录器名称，如果为None则使用默认名称，通常是模块名
    :return: 日志记录器实例
    """
    # 确保日志系统已初始化
    setup_logging()

    if name:
        return logging.getLogger(f'test_framework.{name}')
    else:
        return logging.getLogger('test_framework')


def cleanup_old_logs(keep_days: int = 7) -> None:
    """
    清理旧的日志文件
    :param keep_days: 保留天数，默认7天
    """
    log_dir = os.path.join(os.path.dirname(__file__), "../logs")
    if not os.path.exists(log_dir):
        return

    import time
    current_time = time.time()
    cutoff_time = current_time - (keep_days * 24 * 60 * 60)

    for filename in os.listdir(log_dir):
        if filename.startswith("test_") and filename.endswith(".log"):
            file_path = os.path.join(log_dir, filename)
            if os.path.getctime(file_path) < cutoff_time:
                try:
                    os.remove(file_path)
                    print(f"已删除旧日志文件: {filename}")
                except OSError:
                    pass
