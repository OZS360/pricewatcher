from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView  # ← 追加

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='login', permanent=False)),  # ← 追加: 空URLはloginにリダイレクト
    path('', include('authapp.urls')),  # ログインなどのURL群
    path('', include('authapp.urls')),  # 忘れずに追加
]
