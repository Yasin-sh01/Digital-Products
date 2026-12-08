
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User


class LoginForm(forms.Form):
    username = forms.CharField(
        label='نام کاربری',
        widget=forms.TextInput(attrs={
            'placeholder': 'نام کاربری',
            'autocomplete': 'username',
        })
    )

    password = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'رمز عبور',
            'autocomplete': 'current-password',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            self.user = authenticate(
                username=username,
                password=password,
            )

            if self.user is None:
                raise forms.ValidationError(
                    'نام کاربری یا رمز عبور اشتباه است.'
                )

        return cleaned_data


class RequestEmailCodeForm(forms.Form):
    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'placeholder': 'ایمیل خود را وارد کنید',
            'autocomplete': 'email',
        })
    )


class RegisterForm(forms.Form):
    username = forms.CharField(
        label='نام کاربری',
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام کاربری',
            'autocomplete': 'username',
        })
    )

    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'placeholder': 'ایمیل خود را وارد کنید',
            'autocomplete': 'email',
        })
    )

    password1 = forms.CharField(
        label='رمز عبور',
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'رمز عبور',
            'autocomplete': 'new-password',
        })
    )

    password2 = forms.CharField(
        label='تکرار رمز عبور',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'تکرار رمز عبور',
            'autocomplete': 'new-password',
        })
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'این نام کاربری قبلاً استفاده شده است.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً ثبت شده است.'
            )

        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error(
                'password2',
                'رمزهای عبور یکسان نیستند.'
            )

        return cleaned_data






class ProfileEditForm(forms.Form):
    username = forms.CharField(
        label="نام کاربری",
        max_length=150,
        widget=forms.TextInput(attrs={
            "autocomplete": "username",
        }),
    )

    first_name = forms.CharField(
        label="نام",
        required=False,
    )

    last_name = forms.CharField(
        label="نام خانوادگی",
        required=False,
    )

    email = forms.EmailField(
        label="ایمیل",
        widget=forms.EmailInput(attrs={
            "autocomplete": "email",
        }),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

        self.fields["username"].initial = user.username
        self.fields["first_name"].initial = user.first_name
        self.fields["last_name"].initial = user.last_name
        self.fields["email"].initial = user.email

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError(
                "این نام کاربری قبلاً استفاده شده است."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError(
                "این ایمیل قبلاً ثبت شده است."
            )

        return email


from django.contrib.auth.password_validation import validate_password


class ChangePasswordForm(forms.Form):
    current_password = forms.CharField(
        label="رمز عبور فعلی",
        widget=forms.PasswordInput(
            attrs={"autocomplete": "current-password"}
        ),
    )

    new_password = forms.CharField(
        label="رمز عبور جدید",
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    confirm_password = forms.CharField(
        label="تکرار رمز عبور جدید",
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_current_password(self):
        password = self.cleaned_data["current_password"]

        if not self.user.check_password(password):
            raise forms.ValidationError(
                "رمز عبور فعلی اشتباه است."
            )

        return password

    def clean_new_password(self):
        password = self.cleaned_data["new_password"]
        validate_password(password, user=self.user)
        return password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if (
            new_password
            and confirm_password
            and new_password != confirm_password
        ):
            self.add_error(
                "confirm_password",
                "رمز عبور جدید و تکرار آن یکسان نیستند.",
            )

        return cleaned_data


class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(
        label="رمز عبور جدید",
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    confirm_password = forms.CharField(
        label="تکرار رمز عبور جدید",
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_new_password(self):
        password = self.cleaned_data["new_password"]
        validate_password(password, user=self.user)
        return password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if (
            new_password
            and confirm_password
            and new_password != confirm_password
        ):
            self.add_error(
                "confirm_password",
                "رمز عبور جدید و تکرار آن یکسان نیستند.",
            )

        return cleaned_data


class RecoverAccountForm(forms.Form):
    email = forms.EmailField(
        label="ایمیل ثبت‌شده در حساب",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "ایمیل حساب کاربری",
                "autocomplete": "email",
            }
        ),
    )


class ChangeUsernameForm(forms.Form):
    username = forms.CharField(
        label="نام کاربری جدید",
        max_length=150,
        widget=forms.TextInput(
            attrs={"autocomplete": "username"}
        ),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError(
                "این نام کاربری قبلاً استفاده شده است."
            )

        return username
