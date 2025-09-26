from datetime import datetime


def pytest_configure(config):
    """
    动态生成带时间戳的HTML报告文件名。
    此函数会在pytest初始化时自动调用。
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dynamic_report_name = f"reports/report_{timestamp}.html"

    # 将动态生成的文件名设置给pytest-html插件
    # 如果已经通过命令行或pytest.ini指定了--html，这将会覆盖它
    if hasattr(config.option, 'htmlpath'):
        config.option.htmlpath = dynamic_report_name