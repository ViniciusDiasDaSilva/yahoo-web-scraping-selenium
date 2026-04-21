import datetime
import os
import logging
import pandas as pd
from selenium import webdriver
from selenium.common import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec

log_path = os.path.join(os.getcwd(), "robot_execution.log")
logging.basicConfig(
    filename=log_path,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)


def setup():
    logging.info("Iniciando configurações do driver...")
    edge_options = Options()
    # edge_options.add_argument("--headless")
    edge_options.add_argument("--start-maximized")
    try:
        logging.info("Iniciando o driver...")
        temp_driver = webdriver.Edge(options=edge_options)
        return temp_driver
    except Exception as e:
        print(f"erro ao iniciar o driver {e}")
        raise

def get_news_info(wait_driver: WebDriverWait, idx: int ):
    logging.info(f"Obtendo informação do titulo da noticia")
    title = wait_driver.until(ec.presence_of_element_located((By.XPATH, f"//*[@id='strm']/div/div[1]/ul[1]/li[{idx}]/div/div[2]/h3/a")))
    logging.info(f"Obtendo informação do resumo da noticia")
    describe = wait_driver.until(ec.presence_of_element_located((By.XPATH, f"//*[@id='strm']/div/div[1]/ul[1]/li[{idx}]/div/div[2]/p")))
    logging.info(f"Obtendo informação do topico da noticia")
    topic = wait_driver.until(ec.presence_of_element_located((By.XPATH, f"//*[@id='strm']/div/div[1]/ul[1]/li[{idx}]/div/div[2]/div[1]/div")))
    logging.info(f"Obtendo informação da fonte da noticia")
    partner = wait_driver.until(ec.presence_of_element_located((By.XPATH, f"//*[@id='strm']/div/div[1]/ul[1]/li[{idx}]/div/div[2]/div[2]/div[1]")))
    read_time = ''
    logging.info(f"Obtendo url da noticia ")
    url = title.get_property("href")
    logging.info(f"URL da noticia {url}")

    return {
        'title': title.text,
        'describe': describe.text,
        'topic': topic.text,
        'partner': partner.text,
        'read_time': read_time,
        'url': url
    }

def get_yahoo_news(in_maxnews: int, url_base: str):
    logging.info("Iniciando extração de noticias...")
    driver = setup()
    logging.info("Iniciando wait com driver e 30 seg timeout")
    wait = WebDriverWait(driver, 30)

    lst_json_news = []
    index = 1
    logging.info(f"navigando para {url_base}")
    driver.get(url_base)
    for i in range(0, in_maxnews):
        control_find = False
        while not control_find:
            try:
                logging.info(f"Localizando {i}ª noticia no index {index}")
                wait.until(ec.presence_of_element_located((By.XPATH, f"//*[@id='strm']/div/div[1]/ul[1]/li[{index}]/div/div[2]/h3/a")))
                lst_json_news.append(get_news_info(wait, index))
                logging.info(f"Noticia encontrada no index {index}")
                control_find = True
            except TimeoutException:
                logging.error(f"Timeout: Noticia não encontrada no index {index}")
                print("index não correspnde a uma noticia")
                index += 1

        index += 1

    logging.info("Acessando a noticia com URL para obter o tempo de leitura da noticia")
    for i in range(len(lst_json_news)):
        logging.info(f"Acessando url: {lst_json_news[i]['url']}")
        driver.get(lst_json_news[i]['url'])
        logging.info(f"Obtendo tempo de leitura da noticia {lst_json_news[i]['title']}")
        lst_json_news[i]['read_time'] = wait.until(ec.presence_of_element_located(
                (By.XPATH, '/html/body/div[3]/div[1]/div[2]/main/div[4]/div[1]/div[1]/article/div[1]/div/div/div/header/div[2]/div[1]/div[1]/div/div[2]/div[2]'))).text

    logging.info("Fechando webdriver")
    driver.quit()

    logging.info("Retornando lista de noticias > JSON")

    create_csv_file(lst_json_news)

def create_csv_file(lst_json: list):
    logging.info("Iniciando csv")
    today = datetime.date.today()
    df = pd.DataFrame(lst_json)
    documents = os.path.join(os.path.expanduser("~"), 'Documents')
    destination = os.path.join(documents, f"{today.day}-{today.month}-{today.year}")
    file_path = os.path.join(destination, 'YahooNewsScraping.csv')

    if not os.path.exists(destination):
        os.makedirs(destination)

    df.to_csv(file_path, index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    logging.info("Iniciando scraping")
    get_yahoo_news(in_maxnews=5, url_base='https://news.yahoo.com')
