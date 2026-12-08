
from django.urls import path
from .views import AddToCartView, CartDetailView, RemoveCartItemView, CheckoutView, SandboxPaymentView, MyPurchasesView, PurchasedProductContentView, PurchasedFileView, OrderHistoryView

urlpatterns = [
    path("", CartDetailView.as_view(), name="cart"),
    path(
        "add/<int:product_id>/",
        AddToCartView.as_view(),
        name="add_to_cart",
    ),

    path(
        "remove/<int:item_id>/",
        RemoveCartItemView.as_view(),
        name="remove_from_cart",
    ),

    path(
    "checkout/",
    CheckoutView.as_view(),
    name="checkout",
    ),
    
    path(
    "payment/<uuid:transaction_id>/",
    SandboxPaymentView.as_view(),
    name="sandbox_payment",
    ),

    path(
        "my-purchases/",
        MyPurchasesView.as_view(),
        name="my_purchases",
    ),
    path(
        "my-purchases/<int:product_id>/",
        PurchasedProductContentView.as_view(),
        name="product_content",
    ),
    path(
        "my-files/<int:file_id>/",
        PurchasedFileView.as_view(),
        name="purchased_file",
    ),

    path(
    "history/",
    OrderHistoryView.as_view(),
    name="order_history",
    ),
]
