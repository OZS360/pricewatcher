from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

# ---------- Chromeオプション ----------
options = Options()
#options.add_argument("--headless")  # 画面非表示
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

# ---------- ドライバ起動 ----------
driver = webdriver.Chrome(options=options)
driver.get("https://www.yodobashi.com/?word=PC電源ユニット")

# ---------- 待機（描画待ち） ----------
time.sleep(5)  # ページが重い場合は適宜延長

# ---------- 商品ブロックを取得 ----------
products = driver.find_elements(By.CLASS_NAME, "productListTile")

for product in products:
    try:
        # 商品名
        name = product.find_element(By.CLASS_NAME, "pName").text

        # 商品リンク
        link = product.find_element(By.CSS_SELECTOR, "a.js_productListPostTag").get_attribute("href")

        # メーカー名（上の p タグ）
        maker = product.find_element(By.CSS_SELECTOR, ".pName p").text

        # 発売日
        release = product.find_element(By.CLASS_NAME, "gray").text

        # 価格
        price = product.find_element(By.CLASS_NAME, "productPrice").text

        # ゴールドポイント
        point = product.find_element(By.CLASS_NAME, "goldPoint").text

        # 画像URL
        img_url = product.find_element(By.TAG_NAME, "img").get_attribute("src")

        print(f"📦 商品名: {name}")
        print(f"🔗 URL: {link}")
        print(f"🏢 メーカー: {maker}")
        print(f"🗓️ 発売日: {release}")
        print(f"💰 価格: {price}")
        print(f"🎁 ポイント: {point}")
        print(f"🖼️ 画像URL: {img_url}")
        print("-" * 80)

    except Exception as e:
        print("❌ 取得エラー:", e)

driver.quit()
