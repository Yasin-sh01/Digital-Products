
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views import View

from .forms import (
    LoginForm,
    RequestEmailCodeForm,
    RegisterForm,
    ProfileEditForm,
    
)
from .models import EmailOTP
from django.contrib.auth.mixins import LoginRequiredMixin

from django.contrib.auth import update_session_auth_hash
from .forms import ChangePasswordForm

from django.urls import reverse_lazy
from django.views.generic import UpdateView





class AccountView(View):
    """نمایش صفحه ورود و ثبت‌نام."""

    template_name = "../templates/account.html"

    def get(self, request):
        context = {
            "login_form": LoginForm(),
            "register_form": RegisterForm(),
            "email_form": RequestEmailCodeForm(),
        }
        return render(request, self.template_name, context)


class PasswordLoginView(View):
    """ورود با نام کاربری و رمز عبور."""

    template_name = "../templates/login.html"
    

    def get(self, request):
        return render(request, self.template_name, {'login':LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST)

        if not form.is_valid():
            return render(request, self.template_name, {
                "login_form": form,
                "register_form": RegisterForm(),
                "email_form": RequestEmailCodeForm(),
            })

        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is None:
            form.add_error(None, "نام کاربری یا رمز عبور اشتباه است.")
            return render(request, self.template_name, {
                "login_form": form,
                "register_form": RegisterForm(),
                "email_form": RequestEmailCodeForm(),
            })

        login(request, user)
        return redirect("product_list")


class EmailCodeRequestView(View):
    """درخواست کد ایمیل برای حسابی که از قبل وجود دارد."""

    template_name = "../templates/loginEmail.html"

    def get(self, request):
            return render(request, self.template_name, {'loginemail':RequestEmailCodeForm()})

    def post(self, request):
        form = RequestEmailCodeForm(request.POST)

        if not form.is_valid():
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": RegisterForm(),
                "email_form": form,
            })

        email = form.cleaned_data["email"].strip().lower()

        # ورود با ایمیل فقط برای حساب موجود مجاز است.
        users = User.objects.filter(email__iexact=email)

        if not users.exists():
            form.add_error(
                None,
                "حسابی با این ایمیل پیدا نشد. ابتدا ثبت‌نام کن.",
            )
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": RegisterForm(),
                "email_form": form,
            })

        if users.count() > 1:
            form.add_error(
                None,
                "برای این ایمیل چند حساب ثبت شده است؛ با پشتیبانی تماس بگیر.",
            )
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": RegisterForm(),
                "email_form": form,
            })

        return self.send_code(request, email, "login")

    def send_code(self, request, email, purpose):
        now = timezone.now()

        recent_code = EmailOTP.objects.filter(
            email__iexact=email,
            created_at__gte=now - timedelta(seconds=60),
        ).exists()

        if recent_code:
            messages.error(
                request,
                "برای دریافت کد جدید، کمی صبر کن.",
            )
            return redirect("email_login")

        # کدهای قبلی را دیگر معتبر نمی‌دانیم.
        EmailOTP.objects.filter(
            email__iexact=email,
            is_used=False,
        ).update(is_used=True)

        code = f"{secrets.randbelow(1_000_000):06d}"

        otp = EmailOTP.objects.create(
            email=email,
            code_hash=make_password(code),
            expires_at=now + timedelta(minutes=10),
        )

        try:
            sent = send_mail(
                subject="کد تأیید دیجینو",
                message=(
                    f"کد تأیید شما: {code}\n"
                    "این کد تا ۱۰ دقیقه معتبر است."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

            if sent != 1:
                raise RuntimeError("Email delivery failed.")

        except Exception:
            otp.is_used = True
            otp.save(update_fields=["is_used"])
            messages.error(
                request,
                "ارسال ایمیل ناموفق بود. تنظیمات ایمیل را بررسی کن.",
            )
            return redirect("account")

        request.session["pending_otp_email"] = email
        request.session["pending_otp_purpose"] = purpose

        return redirect("verify_email_code")


class RegisterView(View):
    """ثبت‌نام؛ ایجاد حساب بعد از تأیید کد."""

    template_name = "../templates/Register.html"

    def get(self, request):
        return render(request, self.template_name, {
        "register_form": RegisterForm(),
    })

    def post(self, request):
        form = RegisterForm(request.POST)

        if not form.is_valid():
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": form,
                "email_form": RequestEmailCodeForm(),
            })

        username = form.cleaned_data["username"].strip()
        email = form.cleaned_data["email"].strip().lower()
        password = form.cleaned_data["password1"]
        password2 = form.cleaned_data["password2"]

        if password != password2:
            form.add_error("password2", "رمزهای عبور یکسان نیستند.")
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": form,
                "email_form": RequestEmailCodeForm(),
            })

        if User.objects.filter(username__iexact=username).exists():
            form.add_error("username", "این نام کاربری قبلاً استفاده شده است.")
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": form,
                "email_form": RequestEmailCodeForm(),
            })

        if User.objects.filter(email__iexact=email).exists():
            form.add_error("email", "این ایمیل قبلاً ثبت شده است.")
            return render(request, self.template_name, {
                "login_form": LoginForm(),
                "register_form": form,
                "email_form": RequestEmailCodeForm(),
            })

        # اطلاعات ثبت‌نام موقتاً در session نگهداری می‌شوند.
        request.session["pending_registration"] = {
            "username": username,
            "email": email,
            "password_hash": make_password(password),
        }

        return self.send_registration_code(request, email)

    def send_registration_code(self, request, email):
        now = timezone.now()

        recent_code = EmailOTP.objects.filter(
            email__iexact=email,
            created_at__gte=now - timedelta(seconds=60),
        ).exists()

        if recent_code:
            messages.error(
                request,
                "برای دریافت کد جدید، کمی صبر کن.",
            )
            return redirect("login")

        EmailOTP.objects.filter(
            email__iexact=email,
            is_used=False,
        ).update(is_used=True)

        code = f"{secrets.randbelow(1_000_000):06d}"

        otp = EmailOTP.objects.create(
            email=email,
            code_hash=make_password(code),
            expires_at=now + timedelta(minutes=10),
        )

        try:
            sent = send_mail(
                subject="تأیید ثبت‌نام دیجینو",
                message=(
                    f"کد تأیید ثبت‌نام شما: {code}\n"
                    "این کد تا ۱۰ دقیقه معتبر است."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

            if sent != 1:
                raise RuntimeError("Email delivery failed.")

        except Exception:
            otp.is_used = True
            otp.save(update_fields=["is_used"])
            request.session.pop("pending_registration", None)
            messages.error(request, "ارسال کد تأیید ناموفق بود.")
            return redirect("account")

        request.session["pending_otp_email"] = email
        request.session["pending_otp_purpose"] = "register"

        return redirect("verify_email_code")



class VerifyEmailCodeView(View):
    """بررسی کد ورود، ثبت‌نام یا تغییر ایمیل حساب."""

    template_name = "../templates/verify.html"

    def get(self, request):
        if not request.session.get("pending_otp_email"):
            messages.error(request, "ابتدا درخواست دریافت کد بده.")
            return redirect("email_login")

        return render(request, self.template_name)

    def post(self, request):
        email = request.session.get("pending_otp_email")
        purpose = request.session.get("pending_otp_purpose")
        code = request.POST.get("code", "").strip()

        if not email or purpose not in (
            "login", "register", "profile_email"
        ):
            messages.error(request, "درخواست تأیید معتبر نیست.")
            return redirect("login")

        # برای تغییر ایمیل، کاربر باید همچنان وارد حساب خودش باشد.
        if purpose == "profile_email":
            pending_update = request.session.get(
                "pending_profile_update"
            )

            if (
                not request.user.is_authenticated
                or not pending_update
                or pending_update.get("user_id") != request.user.pk
                or pending_update.get("email") != email
            ):
                messages.error(
                    request,
                    "درخواست تغییر ایمیل معتبر نیست. دوباره تلاش کن.",
                )
                return redirect("profile")

            # ایمیل نباید در این فاصله به حساب دیگری اختصاص یافته باشد.
            if User.objects.filter(
                email__iexact=email
            ).exclude(pk=request.user.pk).exists():
                messages.error(
                    request,
                    "این ایمیل قبلاً به حساب دیگری اختصاص یافته است.",
                )
                return redirect("profile_edit")

        if len(code) != 6 or not code.isdigit():
            return render(request, self.template_name, {
                "error": "کد باید شامل ۶ رقم باشد.",
                "email": email,
            })

        otp = EmailOTP.objects.filter(
            email__iexact=email,
            is_used=False,
            expires_at__gt=timezone.now(),
        ).order_by("-created_at").first()

        if otp is None or not check_password(code, otp.code_hash):
            return render(request, self.template_name, {
                "error": "کد اشتباه است یا اعتبار آن تمام شده است.",
                "email": email,
            })

        # کد فقط یک بار قابل استفاده است.
        otp.is_used = True
        otp.save(update_fields=["is_used"])

        if purpose == "profile_email":
            request.user.email = email
            request.user.save(update_fields=["email"])

            request.session.pop("pending_otp_email", None)
            request.session.pop("pending_otp_purpose", None)
            request.session.pop("pending_profile_update", None)

            messages.success(
                request,
                "ایمیل حساب کاربری با موفقیت تأیید و تغییر داده شد.",
            )
            return redirect("profile")

        elif purpose == "login":
            user = User.objects.filter(
                email__iexact=email
            ).first()

            if user is None:
                messages.error(request, "حساب کاربری پیدا نشد.")
                return redirect("login")

        else:  # register
            registration = request.session.get(
                "pending_registration"
            )

            if not registration:
                messages.error(
                    request,
                    "اطلاعات ثبت‌نام پیدا نشد.",
                )
                return redirect("login")

            if (
                registration.get("email", "").lower() != email.lower()
                or User.objects.filter(
                    username__iexact=registration["username"]
                ).exists()
                or User.objects.filter(
                    email__iexact=registration["email"]
                ).exists()
            ):
                messages.error(
                    request,
                    "نام کاربری یا ایمیل قبلاً ثبت شده است.",
                )
                return redirect("login")

            user = User.objects.create(
                username=registration["username"],
                email=registration["email"],
                password=registration["password_hash"],
            )

            request.session.pop("pending_registration", None)

        login(request, user)

        request.session.pop("pending_otp_email", None)
        request.session.pop("pending_otp_purpose", None)

        return redirect("product_list")







class ProfileView(LoginRequiredMixin, View):
    template_name = "../templates/profile.html"

    def get(self, request):
        form = ProfileEditForm(user=request.user)

        return render(request, self.template_name, {
            "form": form,
        })

    def post(self, request):
        form = ProfileEditForm(
            request.POST,
            user=request.user,
        )

        if not form.is_valid():
            return render(request, self.template_name, {
                "form": form,
            })

        new_username = form.cleaned_data["username"]
        new_first_name = form.cleaned_data["first_name"]
        new_last_name = form.cleaned_data["last_name"]
        new_email = form.cleaned_data["email"]

        request.user.username = new_username
        request.user.first_name = new_first_name
        request.user.last_name = new_last_name

        request.user.save(update_fields=[
            "username",
            "first_name",
            "last_name",
        ])
        # اگر ایمیل تغییر نکرده، کار تمام است.
        if new_email == request.user.email:
            messages.success(
                request,
                "اطلاعات پروفایل با موفقیت ذخیره شد.",
            )
            return redirect("profile")

        # بررسی محدودیت ارسال کد
        now = timezone.now()

        recent_code = EmailOTP.objects.filter(
            email__iexact=new_email,
            created_at__gte=now - timedelta(seconds=60),
        ).exists()

        if recent_code:
            messages.error(
                request,
                "برای دریافت کد جدید، کمی صبر کن.",
            )
            return redirect("profile")

        # غیرفعال کردن کدهای قبلی
        EmailOTP.objects.filter(
            email__iexact=new_email,
            is_used=False,
        ).update(is_used=True)

        code = f"{secrets.randbelow(1_000_000):06d}"

        otp = EmailOTP.objects.create(
            email=new_email,
            code_hash=make_password(code),
            expires_at=now + timedelta(minutes=10),
        )

        try:
            sent = send_mail(
                subject="تأیید ایمیل جدید دیجینو",
                message=(
                    f"کد تأیید ایمیل جدید شما: {code}\n"
                    "این کد تا ۱۰ دقیقه معتبر است."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[new_email],
                fail_silently=False,
            )

            if sent != 1:
                raise RuntimeError("Email delivery failed.")

        except Exception:
            otp.is_used = True
            otp.save(update_fields=["is_used"])

            messages.error(
                request,
                "ارسال کد تأیید ناموفق بود.",
            )
            return redirect("profile")

        # نگهداری اطلاعات لازم برای تأیید ایمیل
        request.session["pending_otp_email"] = new_email
        request.session["pending_otp_purpose"] = "profile_email"
        request.session["pending_profile_update"] = {
            "user_id": request.user.pk,
            "email": new_email,
        }

        messages.success(
            request,
            "کد تأیید به ایمیل جدید ارسال شد.",
        )
        return redirect("verify_email_code")



class ChangePasswordView(LoginRequiredMixin, View):
    template_name = "../templates/change_password.html"

    def get(self, request):
        form = ChangePasswordForm(user=request.user)

        return render(
            request,
            self.template_name,
            {"form": form},
        )

    def post(self, request):
        form = ChangePasswordForm(
            request.POST,
            user=request.user,
        )

        if form.is_valid():
            request.user.set_password(
                form.cleaned_data["new_password"]
            )
            request.user.save()

            # کاربر بعد از تغییر رمز از حساب خارج نمی‌شود.
            update_session_auth_hash(request, request.user)

            messages.success(
                request,
                "رمز عبور با موفقیت تغییر کرد.",
            )
            return redirect("profile")

        return render(
            request,
            self.template_name,
            {"form": form},
        )
