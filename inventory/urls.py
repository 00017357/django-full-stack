from django.urls import path
from .views import (
    ProductListView,
    ProductCreateView,
    ProductUpdateView,
    ProductDeleteView,

    CustomerListView,
    CustomerCreateView,
    CustomerUpdateView,
    CustomerDeleteView,

    SaleListView,
    SaleCreateView,
    SaleUpdateView,
    SaleDeleteView,

    OrderListView,
    create_order,
    update_order,
    OrderDeleteView,

    invoice_pdf
)


urlpatterns = [
    # products
    path("products/", ProductListView.as_view(), name="products"),
    path("products/create/", ProductCreateView.as_view(), name="create_product"),
    path("products/update/<int:pk>/", ProductUpdateView.as_view(), name="update_product"),
    path("products/delete/<int:pk>/", ProductDeleteView.as_view(), name="delete_product"),
    # customers
    path("customers/", CustomerListView.as_view(), name="customers"),
    path("customers/create/", CustomerCreateView.as_view(), name="create_customer"),
    path("customers/update/<int:pk>/", CustomerUpdateView.as_view(), name="update_customer"),
    path("customers/delete/<int:pk>/", CustomerDeleteView.as_view(), name="delete_customer"),
    # sales
    path("sales/", SaleListView.as_view(), name="sales"),
    path("sales/create/", SaleCreateView.as_view(), name="create_sale"),
    path("sales/update/<int:pk>/", SaleUpdateView.as_view(), name="update_sale"),
    path("sales/delete/<int:pk>/", SaleDeleteView.as_view(), name="delete_sale"),
    # orders and order item
    path("orders/", OrderListView.as_view(), name="orders"),
    path("orders/create/", create_order, name="create_order"),
    path("orders/update/<int:pk>/", update_order, name="update_order"),
    path("orders/delete/<int:pk>/", OrderDeleteView.as_view(), name="delete_order"),
    # invoice
    path("orders/<int:pk>/invoice/", invoice_pdf, name="invoice_pdf"),]
