
from itertools import product

from django.shortcuts import render
from django.views import View
from .models import Product
from django.views.generic import ListView

class productslistview(ListView):
    model = Product
    template_name = 'products/products_list.html'
    context_object_name='products'

    class productdetailsview(detailview):
        temlate_name="product/product_detail.html"
        model =product
        context_object_name='product'

   
