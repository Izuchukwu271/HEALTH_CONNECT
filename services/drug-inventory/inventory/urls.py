
from rest_framework.routers import DefaultRouter

from .views import (
    MedicineViewSet,
    MedicineBatchViewSet,
    StockRecordViewSet,
    StockTransactionViewSet,
    StockAlertViewSet,
)

router = DefaultRouter()

router.register("medicines", MedicineViewSet)
router.register("batches", MedicineBatchViewSet)
router.register("stock-records", StockRecordViewSet)
router.register("stock-transactions", StockTransactionViewSet)
router.register("stock-alerts", StockAlertViewSet)

urlpatterns = router.urls
