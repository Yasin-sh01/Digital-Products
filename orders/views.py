
from django.views import View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator

from products.models import Product


from django.utils import timezone
from django.db import transaction
from .models import Cart, CartItem, Order, OrderItem, PaymentAttempt

from django.http import FileResponse
from django.utils.http import content_disposition_header
import mimetypes
import os

from products.models import Product, File
from .models import Order, OrderItem

@method_decorator(require_POST, name="dispatch")
class AddToCartView(LoginRequiredMixin, View):
    def post(self, request, product_id):
        product = get_object_or_404(
            Product,
            pk=product_id,
            is_enable=True,
        )

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        CartItem.objects.get_or_create(
            cart=cart,
            product=product,
        )

        messages.success(
            request,
            "محصول به سبد خرید اضافه شد."
        )

        return redirect("cart")


class CartDetailView(LoginRequiredMixin, View):
    def get(self, request):
        cart = Cart.objects.filter(
            user=request.user
        ).first()

        if cart:
            cart_items = list(
                cart.items.select_related("product")
            )
        else:
            cart_items = []

        total_price = sum(
            item.product.price
            for item in cart_items
        )

        return render(
        request,
        "../templates/cart.html",
        {
            "cart_items": cart_items,
            "total_price": total_price,
            "cart_count": len(cart_items),
        },
    )
@method_decorator(require_POST, name="dispatch")
class RemoveCartItemView(LoginRequiredMixin, View):
    def post(self, request, item_id):
        item = get_object_or_404(
            CartItem,
            pk=item_id,
            cart__user=request.user,
        )

        item.delete()

        messages.success(
            request,
            "محصول از سبد خرید حذف شد."
        )

        return redirect("cart")


class CheckoutView(LoginRequiredMixin, View):
    def post(self, request):
        with transaction.atomic():
            cart = Cart.objects.filter(user=request.user).first()

            if not cart:
                messages.error(request, "سبد خریدت خالی است.")
                return redirect("cart")

            items = list(
                cart.items.select_related("product").select_for_update()
            )

            if not items:
                messages.error(request, "سبد خریدت خالی است.")
                return redirect("cart")

            # بررسی فعال بودن همه محصولات
            if any(not item.product.is_enable for item in items):
                messages.error(
                    request,
                    "یکی از محصولات سبد خرید دیگر قابل خرید نیست."
                )
                return redirect("cart")

            # هر محصول دیجیتال فقط یک بار محاسبه می‌شود
            total_amount = sum(
                item.product.price for item in items
            )

            order = Order.objects.create(
                user=request.user,
                total_amount=total_amount,
                status=Order.Status.PENDING,
            )

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    product_name=item.product.title,
                    unit_price=item.product.price,
                    quantity=1,
                )

            payment = PaymentAttempt.objects.create(
                order=order,
                amount=total_amount,
                provider="sandbox",
            )

            # فقط پس از ثبت سفارش و تراکنش، سبد خرید پاک می‌شود
            cart.items.all().delete()

        return redirect(
            "sandbox_payment",
            transaction_id=payment.transaction_id,
        )

class SandboxPaymentView(LoginRequiredMixin, View):
    def get_payment(self, request, transaction_id):
        return get_object_or_404(
            PaymentAttempt.objects.select_related("order"),
            transaction_id=transaction_id,
            order__user=request.user,
        )

    def get(self, request, transaction_id):
        payment = self.get_payment(request, transaction_id)

        return render(
            request,
            "payment.html",
            {"payment": payment},
        )

    def post(self, request, transaction_id):
        payment = self.get_payment(request, transaction_id)

        # درگاه آزمایشی فقط یک بار اجازه تعیین نتیجه دارد
        with transaction.atomic():
            payment = PaymentAttempt.objects.select_for_update().select_related(
                "order"
            ).get(
                pk=payment.pk,
                order__user=request.user,
            )

            if (
                payment.status != PaymentAttempt.Status.PENDING
                or payment.order.status != Order.Status.PENDING
            ):
                messages.info(request, "این تراکنش قبلاً تعیین تکلیف شده است.")
                return redirect("cart")

            if request.POST.get("result") == "success":
                payment.status = PaymentAttempt.Status.SUCCEEDED
                payment.verified_at = timezone.now()
                payment.save(update_fields=["status", "verified_at"])

                payment.order.status = Order.Status.PAID
                payment.order.paid_at = timezone.now()
                payment.order.save(update_fields=["status", "paid_at"])

            elif request.POST.get("result") == "failed":
                payment.status = PaymentAttempt.Status.FAILED
                payment.save(update_fields=["status"])

                payment.order.status = Order.Status.FAILED
                payment.order.save(update_fields=["status"])

            else:
                messages.error(request, "نتیجه پرداخت نامعتبر است.")
                return redirect(
                    "sandbox_payment",
                    transaction_id=payment.transaction_id,
                )

        return render(
            request,
            "payment.html",
            {"payment": payment, "completed": True},
        )


class MyPurchasesView(LoginRequiredMixin, View):
    def get(self, request):
        products = Product.objects.filter(
            orderitem__order__user=request.user,
            orderitem__order__status=Order.Status.PAID,
        ).distinct()

        return render(
            request,
            "my_purchases.html",
            {"products": products},
        )

class PurchasedProductContentView(LoginRequiredMixin, View):
    def get(self, request, product_id):
        product = get_object_or_404(
            Product.objects.filter(
                orderitem__order__user=request.user,
                orderitem__order__status=Order.Status.PAID,
            ).distinct(),
            pk=product_id,
        )

        files = product.file.filter(is_enable=True)

        return render(
            request,
            "product_content.html",
            {
                "product": product,
                "files": files,
            },
        )


class PurchasedFileView(LoginRequiredMixin, View):
    def get(self, request, file_id):
        purchased_file = get_object_or_404(
            File.objects.filter(
                is_enable=True,
                product__orderitem__order__user=request.user,
                product__orderitem__order__status=Order.Status.PAID,
            ).distinct(),
            pk=file_id,
        )

        content_type = (
            mimetypes.guess_type(purchased_file.file.name)[0]
            or "application/octet-stream"
        )

        response = FileResponse(
            purchased_file.file.open("rb"),
            content_type=content_type,
        )
        response["Content-Disposition"] = "inline"

        return response


class OrderHistoryView(LoginRequiredMixin, View):
    def get(self, request):
        orders = (
            Order.objects
            .filter(user=request.user)
            .prefetch_related("items__product")
            .order_by("-created_at")
        )

        return render(
            request,
            "order_history.html",
            {"orders": orders},
        )