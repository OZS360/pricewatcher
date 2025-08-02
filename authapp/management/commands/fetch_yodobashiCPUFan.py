import chromedriver_autoinstaller
chromedriver_autoinstaller.install()

from django.core.management.base import BaseCommand
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from authapp.models import Component, Price
import time
import re
from datetime import datetime

class Command(BaseCommand):
    help = "ヨドバシからCPUファンの価格情報を取得して保存"

    def handle(self, *args, **kwargs):
        options = Options()
        #options.add_argument("--headless")  # 必要に応じてヘッドレスモードに
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1280,1024")

        try:
            driver = webdriver.Chrome(options=options)
        except Exception as e:
            print("❌ WebDriverの起動に失敗:", e)
            return

        try:
            # CPUファンカテゴリのURLに変更
            driver.get("https://www.yodobashi.com/category/19531/252001/261010/")
            time.sleep(5)

            products = driver.find_elements(By.CLASS_NAME, "productListTile")

            if not products:
                print("⚠️ 商品情報が見つかりませんでした。HTML構造が変わった可能性があります。")
                return

            for product in products:
                try:
                    name = product.find_element(By.CLASS_NAME, "pName").text.strip()
                    url = product.find_element(By.CSS_SELECTOR, "a.js_productListPostTag").get_attribute("href")
                    maker = product.find_element(By.CSS_SELECTOR, ".pName p").text.strip()

                    try:
                        release_text = product.find_element(By.CLASS_NAME, "gray").text.strip()
                        release_date = datetime.strptime(release_text, "%Y/%m/%d").date()
                    except Exception:
                        release_date = None

                    price_text = product.find_element(By.CLASS_NAME, "productPrice").text.strip()
                    price = int(re.sub(r"[^\d]", "", price_text))

                    point_text = product.find_element(By.CLASS_NAME, "goldPoint").text
                    point = int(re.search(r"(\d[\d,]*)", point_text).group(1).replace(",", ""))

                    img_url = product.find_element(By.TAG_NAME, "img").get_attribute("src")

                    component, created = Component.objects.get_or_create(
                        name=name,
                        defaults={
                            'maker': maker,
                            'release_date': release_date,
                            'category': 'CPU_FAN',  # CPUファンカテゴリに変更
                        }
                    )

                    # 既存のカテゴリが違う場合は更新
                    if not created and component.category != 'CPU_FAN':
                        component.category = 'CPU_FAN'
                        component.save()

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

                    print(f"✅ {name} を保存（{price}円）")

                except Exception as e:
                    print("❌ 商品処理失敗:", e)

        except Exception as e:
            print("❌ 全体処理失敗:", e)

        finally:
            driver.quit()
