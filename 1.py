import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture(autouse=True)
def driver():
    driver = webdriver.Chrome()
    driver.get('https://petfriends.skillfactory.ru/login')

    # Авторизация
    driver.find_element(By.ID, 'email').send_keys('dklimko@list.ru')
    driver.find_element(By.ID, 'pass').send_keys('231190lh')
    driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()

    # Проверка успешной авторизации
    assert driver.find_element(By.TAG_NAME, 'h1').text == "PetFriends"

    # Переход на страницу "Мои питомцы"
    driver.find_element(By.CLASS_NAME, 'nav-link').click()

    # Проверка, что таблица питомцев загружена
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, 'all_my_pets'))
    )

    yield driver

    driver.quit()

# ----------------------------------------------------------------------------------------------------------------------#
#1.Присутствуют все питомцы.
def test_check_pets_users(driver):
    pets_number = int(driver.find_element(By.XPATH, '//div[@class=".col-sm-4 left"]').text.split('\n')[1].split(': ')[1])
    rows_pets= WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div#all_my_pets table.table.table-hover tbody tr"))
    )
    assert pets_number == len(rows_pets)


# ----------------------------------------------------------------------------------------------------------------------#
# 2. Хотя бы у половины питомцев есть фото.
def test_photos_of_users_pets(driver):
    # Явное ожидание загрузки всех изображений
    images = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#all_my_pets table tbody tr img"))
    )

    # Проверяем атрибут 'src'. Если он не пустой, значит, фото есть.
    photo_count = 0
    total_pets = len(images)

    for img in images:
        if img.get_attribute('src') not in ('', None):
            photo_count += 1

    # Проверка: фото должно быть хотя бы у половины
    assert photo_count >= total_pets / 2, \
        f"Условие не выполнено. Фото есть у {photo_count} из {total_pets} питомцев."


# ----------------------------------------------------------------------------------------------------------------------#
# 3. У всех питомцев есть имя, возраст и порода.
def test_name_age_breed(driver):
    # Дожидаемся загрузки всех строк питомцев
    rows_pets = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div#all_my_pets table.table tbody tr"))
    )

    num_pets = len(rows_pets)

    # Используем CSS-селекторы для сбора всех ячеек с данными
    # td:nth-child(1) - Имя, td:nth-child(2) - Порода, td:nth-child(3) - Возраст
    # Используем EC.presence_of_all_elements_located для надежности, хотя это не всегда обязательно, если rows_pets уже загружены
    names_elements = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#all_my_pets table.table tbody tr td:nth-child(2)"))
    )
    breeds_elements = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#all_my_pets table.table tbody tr td:nth-child(3)"))
    )
    ages_elements = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#all_my_pets table.table tbody tr td:nth-child(4)"))
    )

    # Собираем данные, проверяя, что они не пустые после обрезки пробелов
    names = [name.text.strip() for name in names_elements if name.text.strip()]
    breeds = [breed.text.strip() for breed in breeds_elements if breed.text.strip()]
    ages = [age.text.strip() for age in ages_elements if age.text.strip()]

    # Проверяем, что количество непустых данных соответствует общему числу питомцев
    assert len(names) == num_pets, f"Не хватает имен. Найдено {len(names)} из {num_pets}."
    assert len(breeds) == num_pets, f"Не хватает пород. Найдено {len(breeds)} из {num_pets}."
    assert len(ages) == num_pets, f"Не хватает возрастов. Найдено {len(ages)} из {num_pets}."


# ----------------------------------------------------------------------------------------------------------------------#
# 4. У всех питомцев разные имена.
def test_names_pets(driver):
    # Получаем элементы, содержащие имена питомцев (второй td в строке, включая td с изображением)
    names_elements = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr/td[1]'))
    )

    # Собираем список имен, очищая от лишних пробелов
    names = [name.text.strip() for name in names_elements]

    # Проверяем, что длина списка имен равна длине множества (уникальных) имен
    assert len(names) == len(set(names)), "Есть повторяющиеся имена питомцев!"


# ----------------------------------------------------------------------------------------------------------------------#
#5.В списке нет повторяющихся питомцев. (Сложное задание).
def test_duplicates_pets(driver):
    pets = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr'))
    )
    #pets = driver.find_elements(By.XPATH, '//*[@id="all_my_pets"]/table/tbody/tr')
    pets_data = [pet.text for pet in pets if pet.text != ""]

    assert len(pets_data) == len(set(pets_data)), "Есть повторяющиеся карточки питомцев!"