from django import forms
from django.forms import ModelForm
from .models import Product
from .models import Customer
from .models import Sale

from django.forms import inlineformset_factory
from .models import Order, OrderItem
# Base form styling
class BaseStyledModelForm(ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()

# Products form
class ProductForm(BaseStyledModelForm):
    class Meta:
        model = Product
        fields = "__all__"

# Customers form
class CustomerForm(BaseStyledModelForm):
    class Meta:
        model = Customer
        fields = "__all__"

# Sales furm
class SaleForm(BaseStyledModelForm):
    class Meta:
        model = Sale
        fields = "__all__"

# Order and order item


class OrderForm(BaseStyledModelForm):
    class Meta:
        model = Order
        fields = ["customer", "status"]


class OrderItemForm(BaseStyledModelForm):
    class Meta:
        model = OrderItem
        fields = ["product", "quantity", "price"]


OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    form=OrderItemForm,
    extra=1,
    can_delete=True
)