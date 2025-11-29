from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from .models import Product
from .forms import ProductForm

from .models import Customer
from .forms import CustomerForm

from .models import Sale
from .forms import SaleForm

from django.contrib import messages
from .models import Order
from .forms import OrderForm, OrderItemFormSet

from django.shortcuts import render
from .models import Product, Customer, Order, Sale
from django.contrib.auth.mixins import LoginRequiredMixin

from django.db import models

from django.db.models.functions import TruncMonth
from django.db.models import Sum


from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

# product
class ProductListView(LoginRequiredMixin, ListView):
    login_url = "login"
    model = Product
    template_name = "products/products.html"
    context_object_name = "products"
    ordering = ["name"]
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()

        search = self.request.GET.get("search")
        category = self.request.GET.get("category")

        if search:
            queryset = queryset.filter(name__icontains=search)

        if category and category != "all":
            queryset = queryset.filter(category__icontains=category)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("search", "")
        context["category"] = self.request.GET.get("category", "all")
        return context


class ProductCreateView(LoginRequiredMixin, CreateView):
    login_url = "login"
    model = Product
    form_class = ProductForm
    template_name = "products/create_product.html"
    success_url = reverse_lazy("products")


class ProductUpdateView(LoginRequiredMixin, UpdateView):
    login_url = "login"
    model = Product
    form_class = ProductForm
    template_name = "products/update_product.html"
    success_url = reverse_lazy("products")


class ProductDeleteView(LoginRequiredMixin, DeleteView):
    login_url = "login"
    model = Product
    template_name = "products/delete_product.html"
    success_url = reverse_lazy("products")


# customers
class CustomerListView(LoginRequiredMixin, ListView):
    login_url = "login"
    model = Customer
    template_name = "customers/customers.html"
    context_object_name = "customers"
    ordering = ["name"]
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get("search")

        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) |
                models.Q(email__icontains=search)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("search", "")
        return context


class CustomerCreateView(LoginRequiredMixin, CreateView):
    login_url = "login"
    model = Customer
    form_class = CustomerForm
    template_name = "customers/create_customer.html"
    success_url = reverse_lazy("customers")


class CustomerUpdateView(LoginRequiredMixin, UpdateView):
    login_url = "login"
    model = Customer
    form_class = CustomerForm
    template_name = "customers/update_customer.html"
    success_url = reverse_lazy("customers")


class CustomerDeleteView(LoginRequiredMixin, DeleteView):
    login_url = "login"
    model = Customer
    template_name = "customers/delete_customer.html"
    success_url = reverse_lazy("customers")


# Sales
class SaleListView(LoginRequiredMixin, ListView):
    login_url = "login"
    model = Sale
    template_name = "sales/sales.html"
    context_object_name = "sales"
    ordering = ["-sale_date"]


class SaleCreateView(LoginRequiredMixin, CreateView):
    login_url = "login"
    model = Sale
    form_class = SaleForm
    template_name = "sales/create_sale.html"
    success_url = reverse_lazy("sales")

    def form_valid(self, form):
        sale = form.save(commit=False)

        # checking for existance in stock
        if sale.product.quantity < sale.quantity:
            messages.error(
                self.request,
                f"Not enough stock for {sale.product.name}. "
                f"Available: {sale.product.quantity}, requested: {sale.quantity}"
            )
            return redirect("create_sale")

        return super().form_valid(form)


class SaleUpdateView(LoginRequiredMixin, UpdateView):
    login_url = "login"
    model = Sale
    form_class = SaleForm
    template_name = "sales/update_sale.html"
    success_url = reverse_lazy("sales")

    # validating form input
    def form_valid(self, form):
        sale = form.save(commit=False)

        if sale.product.quantity < sale.quantity:
            messages.error(
                self.request,
                f"Not enough stock for {sale.product.name}. "
                f"Available: {sale.product.quantity}, requested: {sale.quantity}"
            )
            return redirect("update_sale", pk=self.object.pk)

        return super().form_valid(form)


class SaleDeleteView(LoginRequiredMixin, DeleteView):
    login_url = "login"
    model = Sale
    template_name = "sales/delete_sale.html"
    success_url = reverse_lazy("sales")


# Order and order item
class OrderListView(LoginRequiredMixin, ListView):
    login_url = "login"
    model = Order
    template_name = "orders/orders.html"
    context_object_name = "orders"
    ordering = ["-order_date"]
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()

        search = self.request.GET.get("search")
        status = self.request.GET.get("status")

        if search:
            queryset = queryset.filter(
                customer__name__icontains=search
            )

        if status and status != "all":
            queryset = queryset.filter(status=status)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("search", "")
        context["status"] = self.request.GET.get("status", "all")
        return context


@login_required(login_url="login")
def create_order(request):
    if request.method == "POST":
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():

            # STOCK VALIDATION
            for item_form in formset:
                product = item_form.cleaned_data.get("product")
                quantity = item_form.cleaned_data.get("quantity")

                if product and quantity:
                    if product.quantity < quantity:
                        messages.error(
                            request,
                            f"Not enough stock for {product.name}. "
                            f"Available: {product.quantity}, requested: {quantity}"
                        )
                        return redirect("create_order")

            # If stock OK: save order + items
            order = form.save()
            formset.instance = order
            formset.save()

            messages.success(request, "Order created successfully.")
            return redirect("orders")
    else:
        form = OrderForm()
        formset = OrderItemFormSet()

    return render(request, "orders/create_order.html", {
        "form": form,
        "formset": formset
    })


@login_required(login_url="login")
def update_order(request, pk):
    order = Order.objects.get(pk=pk)

    if request.method == "POST":
        form = OrderForm(request.POST, instance=order)
        formset = OrderItemFormSet(request.POST, instance=order)

        if form.is_valid() and formset.is_valid():

            # STOCK VALIDATION
            for item_form in formset:
                product = item_form.cleaned_data.get("product")
                quantity = item_form.cleaned_data.get("quantity")

                if product and quantity:
                    if product.quantity < quantity:
                        messages.error(
                            request,
                            f"Not enough stock for {product.name}. "
                            f"Available: {product.quantity}, requested: {quantity}"
                        )
                        return redirect("update_order", pk=pk)

            form.save()
            formset.save()
            messages.info(request, "Order updated successfully.")
            return redirect("orders")

    else:
        form = OrderForm(instance=order)
        formset = OrderItemFormSet(instance=order)

    return render(request, "orders/update_order.html", {
        "form": form,
        "formset": formset,
        "order": order
    })


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "orders/delete_order.html"
    success_url = reverse_lazy("orders")


# homepage
from django.db.models.functions import TruncMonth
from django.db.models import Sum, Count


# homepage
@login_required(login_url="login")
def home(request):
    # Low stock (below 5 units)
    low_stock_products = Product.objects.filter(quantity__lt=5)

    # monthly sales
    sales_by_month = (
        Sale.objects.annotate(month=TruncMonth("sale_date"))
        .values("month")
        .annotate(total=Sum("total_price"))
        .order_by("month")
    )

    months = [item["month"].strftime("%b %Y") for item in sales_by_month]
    totals = [float(item["total"]) for item in sales_by_month]

    # monthly orders
    orders_by_month = (
        Order.objects.annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("month")
    )

    order_months = [item["month"].strftime("%b %Y") for item in orders_by_month]
    order_counts = [item["count"] for item in orders_by_month]

    context = {
        "product_count": Product.objects.count(),
        "customer_count": Customer.objects.count(),
        "order_count": Order.objects.count(),
        "sale_count": Sale.objects.count(),
        "low_stock_products": low_stock_products,
        "low_stock_count": low_stock_products.count(),

        # Sales chart
        "months": months,
        "totals": totals,

        # Orders chart
        "order_months": order_months,
        "order_counts": order_counts,
    }

    return render(request, "home.html", context)

# creating invoice
@login_required(login_url="login")
def invoice_pdf(request, pk):
    order = Order.objects.get(pk=pk)
    items = order.items.all()

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="invoice_{order.id}.pdf"'

    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import Table, TableStyle

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # HEADER SECTION
    p.setFillColor(colors.HexColor("#1A73E8"))
    p.rect(0, height - 80, width, 80, fill=True, stroke=False)

    p.setFont("Helvetica-Bold", 24)
    p.setFillColor(colors.white)
    p.drawString(2 * cm, height - 50, f"INVOICE #{order.id}")

    # CUSTOMER INFO BOX
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, height - 110, "Customer Information")

    p.setFont("Helvetica", 12)
    p.drawString(2 * cm, height - 130, f"Name: {order.customer.name}")
    p.drawString(2 * cm, height - 150, f"Email: {order.customer.email}")
    p.drawString(2 * cm, height - 170, f"Order Date: {order.order_date.strftime('%Y-%m-%d %H:%M')}")

    # TABLE DATA
    data = [["Product", "Quantity", "Price", "Total"]]

    total_amount = 0

    for item in items:
        line_total = float(item.price) * item.quantity
        total_amount += line_total
        data.append([
            item.product.name,
            str(item.quantity),
            f"${item.price:.2f}",
            f"${line_total:.2f}"
        ])

    # TABLE STYLING
    table = Table(data, colWidths=[8 * cm, 3 * cm, 3 * cm, 3 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F2F2F7")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 13),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 11),
        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
    ]))

    table.wrapOn(p, width, height)
    table.drawOn(p, 2 * cm, height - 350)

    # GRAND TOTAL SECTION
    p.setFont("Helvetica-Bold", 16)
    p.drawRightString(width - 2 * cm, height - 380, f"Grand Total: ${total_amount:.2f}")

    # FOOTER LINE
    p.setStrokeColor(colors.grey)
    p.setLineWidth(0.3)
    p.line(2 * cm, 50, width - 2 * cm, 50)

    p.setFont("Helvetica", 10)
    p.setFillColor(colors.grey)
    p.drawCentredString(width / 2, 30, "Thank you for your business!")

    p.showPage()
    p.save()

    return response
