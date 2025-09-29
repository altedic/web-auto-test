"""
测试配置模块
包含所有测试相关的常量和配置
"""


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
        "//button[contains(text(), '登录')]",
        "[data-testid='login-button']",
        ".login-btn"
    ]
    
    LOADING_SELECTORS = [
        "div[class*='loading']",
        ".loading",
        ".spinner",
        "[data-testid='loading']"
    ]

    GITHUB_SELECTORS = [
        "//div[contains(@class, 'login-mode-github')]"
    ]


class BrowserConfig:
    """浏览器配置常量"""
    SUPPORTED_BROWSERS = ['chrome', 'firefox']
    DEFAULT_BROWSER = 'chrome'
    
    # Chrome 特定配置
    CHROME_ARGS = [
        # '--headless=new',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-gpu',
        '--remote-allow-origins=*',
        '--disable-extensions',
        '--disable-application-cache',
        '--disable-web-security',
        '--disable-features=VizDisplayCompositor'
    ]
    
    # Firefox 特定配置
    FIREFOX_ARGS = [
        '--headless',
        '--no-sandbox',
        '--disable-dev-shm-usage'
    ]
    
    # Chrome 性能优化配置
    CHROME_PREFS = {
        "profile.managed_default_content_settings.images": 2,
        "profile.default_content_setting_values.notifications": 2
    }