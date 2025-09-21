import pprint
from bs4 import BeautifulSoup
from undetected_chromedriver import Chrome
from selenium.webdriver.common.by import By
import time

driver = Chrome()

url = "https://tvcanais.live/tnt-series/"
driver.get(url)

# list the available buttons to play
divOptionButtons = driver.find_element(By.CLASS_NAME,'botton-player1')
# print(divOptionButtons.get_attribute("outerHTML"))


optionButtons = divOptionButtons.find_elements(By.CLASS_NAME,'input-type1') 
for button in optionButtons:
    time.sleep(5)
    button.click()
    time.sleep(5)
    div = driver.find_element(By.ID,'player1')
    div.click()
    time.sleep(500)
    print()




iframe = driver.find_element(By.TAG_NAME,'iframe')


m3u8 = driver.find_element(By.XPATH,'/html/body/script[1]/text()')#.get_attribute('href')
print(f'href do m3u8 é: {m3u8}')
time.sleep(15)

# div id myM3u8LayerId href contain o m3u8

time.sleep(500)