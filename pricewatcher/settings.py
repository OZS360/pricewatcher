from pathlib import Path
import os  # ← 環境変数読み込みのため追加

BASE_DIR = Path(__file__).resolve().parent.parent

# 本番環境では必ず環境変数に置き換える
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'your-dev-secret-key')

DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

ALLOWED_HOSTS = []  # 本番用に設定（例: ['yourdomain.com']）

# アプリケーション定義
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'authapp',  # ← あなたのアプリ名
    'widget_tweaks',
    'django.contrib.humanize',
]
# settings.py に追加
LOGIN_URL = '/login/'


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'authapp.middleware.TwoFactorMiddleware',  # ← 2FAミドルウェア
]

ROOT_URLCONF = 'pricewatcher.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'authapp' / 'templates'],  # 必要ならここにテンプレートパス追加
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # adminで必要
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'pricewatcher.wsgi.application'

# データベース設定（SQLite開発用）
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# 静的ファイル (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]  # staticディレクトリを追加するなら

# Django 3.2以降の推奨設定（AutoField 警告を防ぐ）
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
