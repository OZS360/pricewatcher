import requests

# ChatworkのAPIトークン
API_TOKEN = 'c40db6c4a65f65e0bcc1ee8a21dbe3d3'

# メッセージを送りたい部屋のID（例：123456789）
ROOM_ID = '405487484'

# 送信するメッセージ本文
message = 'AppSheetからの通知テストです！'

# エンドポイントURL
url = f'https://api.chatwork.com/v2/rooms/{ROOM_ID}/messages'

# ヘッダー
headers = {
    'X-ChatWorkToken': API_TOKEN
}

# ボディ（メッセージデータ）
payload = {
    'body': message
}

# POSTリクエスト送信
response = requests.post(url, headers=headers, data=payload)

# 結果表示
print('Status Code:', response.status_code)
print('Response:', response.text)
