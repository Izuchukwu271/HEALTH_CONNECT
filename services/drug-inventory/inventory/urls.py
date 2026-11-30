
from rest_framework.routers import DefaultRouter

from .views import (
    MedicineViewSet,
    MedicineBatchViewSet,
    StockRecordViewSet,
    StockTransactionViewSet,
)

router = DefaultRouter()

router.register("medicines", MedicineViewSet)
router.register("batches", MedicineBatchViewSet)
router.register("stock-records", StockRecordViewSet)
router.register("stock-transactions", StockTransactionViewSet)

urlpatterns = router.urls
