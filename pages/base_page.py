import os


class BasePage:
    def __init__(self, driver):
        self.driver = driver

    def open(self, url):
        self.driver.get(url)

    def get_current_url(self):
        return self.driver.current_url

    def get_title(self):
        return self.driver.title

    def save_screenshot(self, file_name):
        os.makedirs("screenshots", exist_ok=True)
        self.driver.save_screenshot(os.path.join("screenshots", file_name))