import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService

from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager


BROWSERS = ["chrome", "firefox", "edge"]


@pytest.fixture(scope="session", autouse=True)
def create_folders():
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("allure-results", exist_ok=True)


@pytest.fixture(params=BROWSERS)
def driver(request):
    browser = request.param

    if browser == "chrome":
        options = webdriver.ChromeOptions()
        options.add_argument("--window-size=1280,720")
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

    elif browser == "firefox":
        options = webdriver.FirefoxOptions()
        service = FirefoxService(executable_path=r"C:\WebDriver\geckodriver.exe")
        driver = webdriver.Firefox(service=service, options=options)
        driver.set_window_size(1280, 720)

    elif browser == "edge":
        options = webdriver.EdgeOptions()
        service = EdgeService(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service, options=options)
        driver.set_window_size(1280, 720)

    else:
        raise ValueError(f"Браузер {browser} не поддерживается")

    driver.implicitly_wait(5)

    yield driver

    driver.quit()