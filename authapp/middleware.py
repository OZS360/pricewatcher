from django.shortcuts import redirect

class TwoFactorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print("📌 request.path:", request.path)  # ← ログ出力

        # ここで許可するパス一覧
        exempt_paths = [
            "/",             # トップページ
            "/login",        # ログインページ
            "/verify-2fa",   # 2FA認証ページ
            "/logout",       # ログアウト
            "/setup-2fa",    # 2FAセットアップ
            "/admin",        # 管理画面
            "/static",       # 静的ファイル
        ]

        # ログイン済みかつ 2FA未認証の場合にチェック
        if request.user.is_authenticated and not request.session.get("is_2fa_authenticated"):
            if not any(request.path.startswith(p) for p in exempt_paths):
                print("🔒 2FA未認証 → verify_2faへリダイレクト")
                return redirect("verify_2fa")

        return self.get_response(request)
