import re
import json
import allure
import pytest
import requests

from pages.base_page import BasePage


REDIRECT_STATUSES = [301, 302, 303, 307, 308]
SERVER_ERROR_STATUSES = [500, 502]


def make_safe_filename(value: str) -> str:
    value = value.replace("https://", "").replace("http://", "")
    value = re.sub(r"[^a-zA-Z0-9._-]+", "_", value)
    return value[:120]


def attach_response_info(name: str, response):
    data = {
        "url": response.url,
        "status_code": response.status_code,
        "headers": dict(response.headers),
    }
    allure.attach(
        json.dumps(data, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON
    )


def attach_redirect_chain(name: str, response):
    chain = {
        "history": [
            {
                "step": i,
                "status_code": item.status_code,
                "url": item.url,
                "location": item.headers.get("Location")
            }
            for i, item in enumerate(response.history, start=1)
        ],
        "final": {
            "status_code": response.status_code,
            "url": response.url
        }
    }
    allure.attach(
        json.dumps(chain, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON
    )


def attach_browser_state(driver, name: str):
    data = {
        "browser": driver.capabilities.get("browserName", "unknown"),
        "current_url": driver.current_url,
        "title": driver.title,
    }
    allure.attach(
        json.dumps(data, ensure_ascii=False, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON
    )


@allure.feature("Редиректы и статус-коды")
class TestRedirects:

    @allure.title("Проверка редиректа, итогового URL и заголовка Location")
    @pytest.mark.parametrize(
        "url, expected_first_status, expected_final_status",
        [
            ("https://httpbin.org/redirect/1", 302, 200),
            ("https://httpbin.org/status/404", 404, 404),
            ("https://httpbin.org/status/500", 500, 500),
        ],
        ids=[
            "redirect_1_302_to_200",
            "status_404",
            "status_500"
        ]
    )
    def test_status_codes_and_redirects(self, driver, url, expected_first_status, expected_final_status):
        page = BasePage(driver)
        browser_name = driver.capabilities.get("browserName", "unknown")
        case_name = make_safe_filename(url)

        with allure.step("Отправить HTTP-запрос без редиректов"):
            response = requests.get(url, allow_redirects=False, timeout=15)
            attach_response_info("initial_response", response)

        with allure.step("Проверить первичный статус-код"):
            if expected_first_status == 500:
                assert response.status_code in SERVER_ERROR_STATUSES, (
                    f"Ожидался один из серверных статусов {SERVER_ERROR_STATUSES}, "
                    f"получен {response.status_code}"
                )
            else:
                assert response.status_code == expected_first_status, (
                    f"Ожидался статус {expected_first_status}, получен {response.status_code}"
                )

        if expected_first_status in REDIRECT_STATUSES:
            with allure.step("Проверить наличие заголовка Location"):
                assert "Location" in response.headers, "Отсутствует заголовок Location"
                allure.attach(
                    response.headers.get("Location", ""),
                    name="location_header",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step("Получить конечный ответ с учетом редиректов"):
                final_response = requests.get(url, allow_redirects=True, timeout=15)
                attach_response_info("final_response", final_response)
                attach_redirect_chain("redirect_chain", final_response)

            with allure.step(f"Проверить конечный статус-код: ожидается {expected_final_status}"):
                assert final_response.status_code == expected_final_status, (
                    f"Ожидался конечный статус {expected_final_status}, получен {final_response.status_code}"
                )

            with allure.step("Открыть URL в браузере"):
                page.open(url)

            with allure.step("Проверить, что браузер перешел на конечный URL"):
                attach_browser_state(driver, "browser_state_after_redirect")
                assert page.get_current_url() == final_response.url, (
                    f"Ожидался URL {final_response.url}, получен {page.get_current_url()}"
                )

        else:
            with allure.step("Открыть URL в браузере"):
                page.open(url)

            with allure.step("Проверить, что текущий URL соответствует открытому"):
                attach_browser_state(driver, "browser_state_no_redirect")
                assert page.get_current_url() == url, (
                    f"Ожидался URL {url}, получен {page.get_current_url()}"
                )

        with allure.step("Сделать скриншот результата"):
            page.save_screenshot(f"{browser_name}_status_codes_{case_name}.png")
            allure.attach.file(
                f"screenshots/{browser_name}_status_codes_{case_name}.png",
                name=f"screenshot_{browser_name}_{case_name}",
                attachment_type=allure.attachment_type.PNG
            )

    @allure.title("Проверка цепочки редиректов")
    def test_redirect_chain(self, driver):
        page = BasePage(driver)
        browser_name = driver.capabilities.get("browserName", "unknown")
        url = "https://httpbin.org/redirect/3"

        with allure.step("Отправить запрос с автоматическим следованием по редиректам"):
            response = requests.get(url, allow_redirects=True, timeout=15)
            attach_response_info("redirect_chain_final_response", response)
            attach_redirect_chain("redirect_chain_details", response)

        with allure.step("Собрать историю редиректов"):
            history_statuses = [item.status_code for item in response.history]
            allure.attach(
                json.dumps(history_statuses, ensure_ascii=False, indent=2),
                name="redirect_history_statuses",
                attachment_type=allure.attachment_type.JSON
            )

        with allure.step("Проверить количество редиректов"):
            assert len(history_statuses) == 3, (
                f"Ожидалось 3 редиректа, получено {len(history_statuses)}"
            )

        with allure.step("Проверить, что все промежуточные статусы относятся к редиректам"):
            assert all(code in REDIRECT_STATUSES for code in history_statuses), (
                f"Обнаружены невалидные статусы в цепочке: {history_statuses}"
            )

        with allure.step("Проверить конечный статус-код"):
            assert response.status_code == 200, (
                f"Ожидался конечный статус 200, получен {response.status_code}"
            )

        with allure.step("Открыть URL в браузере"):
            page.open(url)

        with allure.step("Проверить, что браузер открыл страницу"):
            attach_browser_state(driver, "browser_state_redirect_chain")
            current_url = page.get_current_url()
            assert current_url, "Браузер не открыл страницу"

        with allure.step("Сделать скриншот результата"):
            page.save_screenshot(f"{browser_name}_redirect_chain_httpbin_redirect_3.png")
            allure.attach.file(
                f"screenshots/{browser_name}_redirect_chain_httpbin_redirect_3.png",
                name=f"screenshot_redirect_chain_{browser_name}",
                attachment_type=allure.attachment_type.PNG
            )

    @allure.title("Проверка значения заголовка Location")
    def test_location_header_value(self, driver):
        page = BasePage(driver)
        browser_name = driver.capabilities.get("browserName", "unknown")
        url = "https://httpbin.org/redirect-to?url=https://example.com"

        with allure.step("Отправить запрос без автоматического редиректа"):
            response = requests.get(url, allow_redirects=False, timeout=15)
            attach_response_info("location_header_response", response)

        with allure.step("Проверить, что статус относится к редиректам"):
            assert response.status_code in REDIRECT_STATUSES, (
                f"Ожидался редирект-статус, получен {response.status_code}"
            )

        with allure.step("Проверить наличие заголовка Location"):
            assert "Location" in response.headers, "Отсутствует заголовок Location"

        with allure.step("Проверить точное значение заголовка Location"):
            location_value = response.headers["Location"]
            allure.attach(
                location_value,
                name="location_header_value",
                attachment_type=allure.attachment_type.TEXT
            )
            assert location_value == "https://example.com", (
                f"Ожидался Location=https://example.com, получено {location_value}"
            )

        with allure.step("Открыть URL в браузере"):
            page.open(url)

        with allure.step("Проверить, что браузер перешел на example.com"):
            attach_browser_state(driver, "browser_state_location_header")
            assert "example.com" in page.get_current_url()

        with allure.step("Сделать скриншот результата"):
            page.save_screenshot(f"{browser_name}_location_header_example_com.png")
            allure.attach.file(
                f"screenshots/{browser_name}_location_header_example_com.png",
                name=f"screenshot_location_header_{browser_name}",
                attachment_type=allure.attachment_type.PNG
            )