
from django.urls import path
from .views import (
    PasswordLoginView,
    EmailCodeRequestView,
    RegisterView,
    VerifyEmailCodeView,
    ProfileView,
    ChangePasswordView,
)

urlpatterns = [
    path("login/", PasswordLoginView.as_view(), name="login"),
    path("email-login/", EmailCodeRequestView.as_view(), name="email_login"),
    path("register/", RegisterView.as_view(), name="register"),
    path("verify-email/", VerifyEmailCodeView.as_view(), name="verify_email_code"),

    path("profile/", ProfileView.as_view(), name="profile"),
    path(
        "profile/change-password/",
        ChangePasswordView.as_view(),
        name="change_password",
    ),
]
