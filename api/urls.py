from django.urls import path
from .views import products_collection, product_detail

urlpatterns = [
    path("products/", products_collection),
    path("products/<int:product_id>/", product_detail),
]