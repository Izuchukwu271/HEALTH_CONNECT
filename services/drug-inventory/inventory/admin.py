from django.contrib import admin
from .models import Medicine, MedicineBatch, StockRecord, StockTransaction
from .models import StockAlert



admin.site.register(Medicine)
admin.site.register(MedicineBatch)
admin.site.register(StockRecord)
admin.site.register(StockTransaction)
admin.site.register(StockAlert)