from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CustomerViewSet, OrderViewSet, SaleViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="api-products")
router.register("customers", CustomerViewSet, basename="api-customers")
router.register("orders", OrderViewSet, basename="api-orders")
router.register("sales", SaleViewSet, basename="api-sales")

urlpatterns = router.urls