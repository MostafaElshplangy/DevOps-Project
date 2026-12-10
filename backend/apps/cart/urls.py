from django.urls import path

from .views import CartItemView, CartView, ClearCartView, MergeCartView

urlpatterns = [
    # Canonical endpoints.
    path("cart/", CartView.as_view(), name="cart"),
    path("cart/items/", CartView.as_view(), name="cart-items"),
    path("cart/items/<int:pk>/", CartItemView.as_view(), name="cart-item"),
    path("cart/clear/", ClearCartView.as_view(), name="cart-clear"),
    path("cart/merge/", MergeCartView.as_view(), name="cart-merge"),
    # Backwards-compatible alias for previous clients.
    path("cart/<int:pk>/", CartItemView.as_view(), name="cart-item-legacy"),
]
