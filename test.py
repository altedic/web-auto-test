from selenium import webdriver
from selenium.common import NoSuchElementException, ElementNotInteractableException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait


def get_default_chrome_options():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    # options.add_argument("--headless=new")
    options.page_load_strategy = 'normal'
    return options


def get_default_firefox_options():
    options = webdriver.FirefoxOptions()
    options.add_argument("--no-sandbox")
    options.page_load_strategy = 'normal'
    return options


def get_default_edge_options():
    options = webdriver.EdgeOptions()
    options.add_argument("--no-sandbox")
    options.page_load_strategy = 'normal'
    return options


def choose_driver(browser_name):
    if browser_name == 'chrome':
        return webdriver.Chrome(options=get_default_chrome_options())
    elif browser_name == 'firefox':
        return webdriver.Firefox(options=get_default_firefox_options())
    else:
        raise ValueError(f"Unknown browser name: {browser_name}")


def test_page_load_strategy_normal():
    driver = choose_driver('chrome')

    driver.get('https://cloudstudio.net/home')
    title = driver.title
    print(title)

    button_login = driver.find_element(By.XPATH,
                                       "//button[.//span[contains(@class, 't-button__text') and contains(text(), '登录')]]")
    print(button_login.text)

    # button_login.click()

    driver.quit()


if __name__ == '__main__':
    test_page_load_strategy_normal()
