from django.core.management.base import BaseCommand
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from authapp.models import Component, Price
import chromedriver_autoinstaller
import re, time
from datetime import datetime

class Command(BaseCommand):
    help = "ヨドバシから指定カテゴリのPCパーツを取得"

    def add_arguments(self, parser):
        parser.add_argument("category", type=str, help="カテゴリ名 (例: CPU, GPU)")

    def handle(self, *args, **options):
        category = options['category'].upper()
        keyword_map = {
            'CPU': "CPU",
            'GPU': "グラフィックボード",
            'MEMORY': "メモリ",
            'MOTHERBOARD': "マザーボード",
        }
        keyword = keyword_map.get(category, "PCパーツ")

        chromedriver_autoinstaller.install()
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        driver = webdriver.Chrome(options=options)

        try:
            search_url = f"https://www.yodobashi.com/?word={keyword}"
            driver.get(search_url)
            time.sleep(5)

            products = driver.find_elements(By.CLASS_NAME, "productListTile")
            for product in products:
                try:
                    name = product.find_element(By.CLASS_NAME, "pName").text.strip()
                    url = product.find_element(By.CSS_SELECTOR, "a.js_productListPostTag").get_attribute("href")
                    maker = product.find_element(By.CSS_SELECTOR, ".pName p").text.strip()

                    try:
                        release_text = product.find_element(By.CLASS_NAME, "gray").text.strip()
                        release_date = datetime.strptime(release_text, "%Y/%m/%d").date()
                    except:
                        release_date = None

                    price_text = product.find_element(By.CLASS_NAME, "productPrice").text.strip()
                    price = int(re.sub(r"[^\d]", "", price_text))

                    point_text = product.find_element(By.CLASS_NAME, "goldPoint").text
                    point = int(re.search(r"(\d[\d,]*)", point_text).group(1).replace(",", ""))

                    img_url = product.find_element(By.TAG_NAME, "img").get_attribute("src")

                    component, _ = Component.objects.get_or_create(
                        name=name,
                        defaults={
                            'maker': maker,
                            'release_date': release_date,
                            'category': category
                        }
                    )

                    Price.objects.update_or_create(
                        component=component,
                        store_name="ヨドバシ",
                        defaults={
                            'url': url,
                            'image_url': img_url,
                            'price': price,
                            'point': point
                        }
                    )

                    print(f"✅ {name}（{category}）を保存 - {price}円")

                except Exception as e:
                    print("❌ 商品処理失敗:", e)

        finally:
            driver.quit()
