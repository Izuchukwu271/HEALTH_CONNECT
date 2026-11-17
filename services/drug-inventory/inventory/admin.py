from django.contrib import admin
from .models import Medicine, MedicineBatch, StockRecord, StockTransaction

admin.site.register(Medicine)
admin.site.register(MedicineBatch)
admin.site.register(StockRecord)
admin.site.register(StockTransaction)