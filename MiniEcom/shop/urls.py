from django.urls import path,include
from . import views
from rest_framework.routers import DefaultRouter
from .api_views import ProductViewSet, OrderViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'orders', OrderViewSet)
urlpatterns = [
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.add_product, name="add_product"), 
    path("products/<int:product_id>/edit/", views.edit_product, name="edit_product"),  
    path("products/<int:product_id>/delete/", views.delete_product, name="delete_product"),
    path("cart/", views.view_cart, name="view_cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
   path("orders/", views.orders, name="orders"),
    path("orders/<int:order_id>/update/", views.update_order, name="update_order"),
    path("orders/<int:order_id>/delete/", views.delete_order, name="delete_order"),
   path("api/", include(router.urls)),
    path("profile/", views.view_profile, name="view_profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/delete/", views.delete_profile, name="delete_profile"),
    path("orders/items/<int:item_id>/edit/", views.edit_order_item, name="edit_order_item"),
path("orders/items/<int:item_id>/delete/", views.delete_order_item, name="delete_order_item"),
path("orders/<int:order_id>/items/add/", views.add_order_item, name="add_order_item"),

     ]
