# authapp/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth.models import User
from .models import UserProfile
import pyotp
import qrcode
import base64
from io import BytesIO
import logging
from .forms import PcBuildForm
from authapp.models import Price
from django.http import JsonResponse
from .models import Component
# views.py
from .models import PCBuild
from django.contrib import messages  # ← これを忘れずに！ S

logger = logging.getLogger(__name__)

MAX_FAILED_ATTEMPTS = 3
LOCKOUT_TIME_MINUTES = 1

def login_view(request):
    logger.info("📌 request.path: %s", request.path)

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        token = request.POST.get("token")

        # トークンがない = 1段階目ログイン
        if not token:
            user = authenticate(request, username=username, password=password)
            if user:
                # セッションに保存（安全な一時領域）
                request.session["temp_username"] = username
                request.session["temp_password"] = password
                return render(request, "login.html", {
                    "username": username,
                    "show_token": True,
                })
            else:
                # 認証失敗時のロック処理（省略）
                return render(request, "login.html", {
                    "error": "ユーザー名またはパスワードが違います",
                    "show_token": False
                })

        # トークンあり = 2段階目
        username = request.session.get("temp_username")
        password = request.session.get("temp_password")

        if not username or not password:
            return render(request, "login.html", {
                "error": "セッションが無効です。再度ログインしてください。",
                "show_token": False
            })

        user = authenticate(request, username=username, password=password)
        if user is None:
            return render(request, "login.html", {
                "error": "ユーザー名またはパスワードが無効です",
                "show_token": False
            })

        user_profile = UserProfile.objects.get(user=user)
        totp = pyotp.TOTP(user_profile.otp_secret)
        if totp.verify(token):
            login(request, user)
            request.session.pop("temp_username", None)
            request.session.pop("temp_password", None)
            return redirect("home")
        else:
            return render(request, "login.html", {
                "error": "認証コードが間違っています",
                "username": username,
                "show_token": True,
            })

    return render(request, "login.html", {"show_token": False})


def setup_2fa(request):
    # クエリパラメータでユーザー名を取得（例: /setup-2fa/?username=ozs）
    username = request.GET.get('username')
    if not username:
        return render(request, 'setup_2fa.html', {'error': 'ユーザー名が指定されていません'})

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return render(request, 'setup_2fa.html', {'error': '指定されたユーザーが存在しません'})

    profile, _ = UserProfile.objects.get_or_create(user=user)

    # 新しいOTPシークレットを生成
    otp_secret = pyotp.random_base32()
    profile.otp_secret = otp_secret
    profile.save()

    totp = pyotp.TOTP(otp_secret)
    uri = totp.provisioning_uri(name=user.username, issuer_name="PriceWatcher")

    qr = qrcode.make(uri)
    buffered = BytesIO()
    qr.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()

    return render(request, 'setup_2fa.html', {
        'qr_code': img_str,
        'secret': otp_secret,
    })

@login_required
def home_view(request):
    return render(request, "home.html")

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")

def index_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    return redirect("login")

def get_price_for_component(component):
    price_obj = component.price_set.order_by('-last_updated').first()
    return price_obj.price if price_obj else None

from django.shortcuts import redirect

def create_pc_build(request):
    budget = request.GET.get('budget')
    if budget is not None:
        try:
            budget = int(budget)
        except ValueError:
            budget = None

    if request.method == 'POST':
        form = PcBuildForm(request.POST, budget=budget)
        if form.is_valid():
            build = form.save()  # ← commit=Trueで保存

            return redirect('build_success')  # 成功URLにリダイレクト
        else:
            # バリデーションエラー時の処理
            prices = {field: None for field in ['cpu', 'gpu', 'memory', 'motherboard', 'power', 'pc_case', 'ssd_m2', 'cpu_fan']}
            context = {'form': form, 'prices': prices, 'total_price': 0}
            return render(request, 'create_build.html', context)

    else:
        form = PcBuildForm(budget=budget)
        prices = {field: None for field in ['cpu', 'gpu', 'memory', 'motherboard', 'power', 'pc_case', 'ssd_m2', 'cpu_fan']}
        context = {'form': form, 'prices': prices, 'total_price': 0}
        return render(request, 'create_build.html', context)


def get_price_for_component(component):
    price_obj = component.price_set.order_by('-last_updated').first()
    return price_obj.price if price_obj else None

def build_success(request):
    return render(request, 'build_success.html')



def get_component_price(request):
    component_id = request.GET.get('component_id')
    try:
        component = Component.objects.get(id=component_id)
        price_obj = component.price_set.order_by('-last_updated').first()
        price = price_obj.price if price_obj else None
        return JsonResponse({'price': price})
    except Component.DoesNotExist:
        return JsonResponse({'price': None})



def get_price(request):
    component_id = request.GET.get('component_id')
    try:
        component = Component.objects.get(id=component_id)
        latest_price = component.price_set.order_by('-last_updated').first()
        price = latest_price.price if latest_price else None
        return JsonResponse({'price': price})
    except Component.DoesNotExist:
        return JsonResponse({'price': None})




@login_required
def pc_build_list(request):
    builds = PCBuild.objects.all()
    return render(request, 'pc_build_list.html', {'builds': builds})

# views.py
from django.shortcuts import get_object_or_404

@login_required
def pc_build_detail(request, pk):
    build = get_object_or_404(PCBuild, pk=pk)
    return render(request, 'pc_build_detail.html', {'build': build})

def delete_build(request, pk):
    build = get_object_or_404(PCBuild, pk=pk)

    # 削除処理
    build.delete()

    messages.success(request, f'構成「{build.name}」を削除しました。')
    return redirect('pc_build_list')  # builds一覧のURL名