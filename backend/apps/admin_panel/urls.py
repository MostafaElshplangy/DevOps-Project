from django.urls import path

from .views.users import (
    AdminUserListView,
    AdminUserUpdateView,
    AdminUserDeleteView,
)

from .views.products import (
    AdminCategoryListView,
    AdminCategoryCreateView,
    AdminCategoryDetailView,
    AdminProductListView,
    AdminProductDetailView,
    AdminProductSoftDeleteView,
    AdminProductUpdateView,
    AdminProductCreateView,
    AdminProductRestoreView,
    AdminProductApproveView,
    AdminProductRejectView,
)

from .views.orders import (
    AdminOrderListView,
    AdminOrderDetailView,
    AdminOrderStatusUpdateView,
    AdminCancelOrderView
)

from .views.banners import *

urlpatterns = [

    # Users

    path(
        "users/",
        AdminUserListView.as_view(),
        name="admin-users-list"
    ),

    path(
        "users/<int:pk>/",
        AdminUserUpdateView.as_view(),
        name="admin-user-update"
    ),

    path(
        "users/<int:pk>/delete/",
        AdminUserDeleteView.as_view(),
        name="admin-user-delete"
    ),

    # Categories

    path(
        "categories/",
        AdminCategoryListView.as_view(),
        name="admin-category-list"
    ),

    path(
        "categories/create/",
        AdminCategoryCreateView.as_view(),
        name="admin-category-create"
    ),

    path(
        "categories/<int:pk>/",
        AdminCategoryDetailView.as_view(),
        name="admin-category-detail"
    ),

    # Products

    path(
        "products/",
        AdminProductListView.as_view(),
        name="admin-product-list"
    ),

    path(
        "products/<int:pk>/",
        AdminProductDetailView.as_view(),
        name="admin-product-detail"
    ),

    path(
        "products/<int:pk>/delete/",
        AdminProductSoftDeleteView.as_view(),
        name="admin-product-delete"
    ),

    path(
        "products/<int:pk>/update/",
        AdminProductUpdateView.as_view(),
        name="admin-product-update"
    ),
    
    path(
    "products/create/",
    AdminProductCreateView.as_view(),
    name="admin-product-create"
    ),
    path(
        "products/<int:pk>/restore/",
        AdminProductRestoreView.as_view(),
        name="admin-product-restore"
    ),
    path(
    "products/<int:pk>/approve/",
    AdminProductApproveView.as_view(),
    name="admin-product-approve"
    ),

    path(
        "products/<int:pk>/reject/",
        AdminProductRejectView.as_view(),
        name="admin-product-reject"
    ),
    # Orders

    path(
        "orders/",
        AdminOrderListView.as_view(),
        name="admin-orders-list"
    ),

    path(
        "orders/<int:order_id>/",
        AdminOrderDetailView.as_view(),
        name="admin-order-detail"
    ),

    path(
        "orders/<int:order_id>/update-status/",
        AdminOrderStatusUpdateView.as_view(),
        name="admin-order-update-status"
    ),

    # Alias used by the Angular admin panel.
    path(
        "orders/<int:order_id>/status/",
        AdminOrderStatusUpdateView.as_view(),
        name="admin-order-status"
    ),

    path(
        "orders/<int:order_id>/cancel/",
        AdminCancelOrderView.as_view(),
        name="admin-order-cancel"
    ),

    path(
        "banners/",
        BannerListView.as_view(),
        name="admin-banners-list"
    ),


    path(
        "banners/<int:banner_id>/",
        BannerDetailView.as_view(),
        name="admin-banner-detail"
    ),


    path(
        "banners/create/",
        BannerCreateView.as_view(),
        name="admin-banner-create"
    ),

    path(
        "banners/<int:banner_id>/update/",
        BannerUpdateView.as_view(),
        name="admin-banner-update"
    ),

    path(
        "banners/<int:banner_id>/delete/",
        BannerDeleteView.as_view(),
        name="admin-banner-delete"
    ),
    
]