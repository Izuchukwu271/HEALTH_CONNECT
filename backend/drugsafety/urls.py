# backend/drug_safety/urls.py
from django.urls import path
from .views import (
    AcknowledgeRecallActionView,
    RecallFacilityActionListView,
    RecallNoticeDetailView,
    RecallNoticeListCreateView,
)

urlpatterns = [
    path("recalls/", RecallNoticeListCreateView.as_view(), name="recall-list-create"),
    path("recalls/<uuid:pk>/", RecallNoticeDetailView.as_view(), name="recall-detail"),
    path("recall-actions/", RecallFacilityActionListView.as_view(), name="recall-action-list"),
    path(
        "recall-actions/<uuid:pk>/acknowledge/",
        AcknowledgeRecallActionView.as_view(),
        name="recall-action-acknowledge",
    ),
]