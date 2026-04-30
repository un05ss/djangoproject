from django.urls import path
from .views import  productdetailsview,productslistview

urlpatterns = [
    path(' ' , productdetailsview.as_view(), name='products-list'),
    path('product/<int:pk>',productdetailsview.as_view(),name='product_detail'),
 
]