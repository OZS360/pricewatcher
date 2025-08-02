from django.urls import path
from django.shortcuts import redirect
from authapp import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("setup-2fa/", views.setup_2fa, name="setup_2fa"),
    path("home/", views.home_view, name="home"),
    path("logout/", views.logout_view, name="logout"),

    # 最初のURL "/" にアクセスしたら login に飛ばす
    path('', lambda request: redirect('login')),

    path('create-build/', views.create_pc_build, name='create_build'),
    path('build-success/', views.build_success, name='build_success'),
    path('api/get-price/', views.get_price, name='get_price'),
    # ここにAjaxで価格取得用のパスを追加
    #path('api/get-price/', views.get_component_price, name='get_component_price'),
    # urls.py
    path('builds/', views.pc_build_list, name='pc_build_list'),
    # urls.py
    path('builds/<int:pk>/', views.pc_build_detail, name='pc_build_detail'),
        # ...既存のURLパターン
    path('builds/delete/<int:pk>/', views.delete_build, name='delete_build'),
]
