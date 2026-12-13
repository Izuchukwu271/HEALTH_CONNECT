# backend/drug_safety/views.py
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RecallFacilityAction, RecallNotice
from .serializers import RecallFacilityActionSerializer, RecallNoticeSerializer


class RecallNoticeListCreateView(generics.ListCreateAPIView):
    queryset = RecallNotice.objects.prefetch_related("recalled_batches").all()
    serializer_class = RecallNoticeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class RecallNoticeDetailView(generics.RetrieveUpdateAPIView):
    queryset = RecallNotice.objects.prefetch_related("recalled_batches", "facility_actions").all()
    serializer_class = RecallNoticeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class RecallFacilityActionListView(generics.ListAPIView):
    serializer_class = RecallFacilityActionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = RecallFacilityAction.objects.all()
        recall_id = self.request.query_params.get("recall_id")
        facility_id = self.request.query_params.get("facility_id")
        if recall_id:
            queryset = queryset.filter(recall_notice_id=recall_id)
        if facility_id:
            queryset = queryset.filter(facility_id=facility_id)
        return queryset


class AcknowledgeRecallActionView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def patch(self, request, pk):
        action = generics.get_object_or_404(RecallFacilityAction, pk=pk)
        data = request.data.copy()
        if not data.get("acknowledged_at"):
            data["acknowledged_at"] = timezone.now()
        if not data.get("acknowledgement_status"):
            data["acknowledgement_status"] = RecallFacilityAction.AcknowledgementStatus.ACKNOWLEDGED

        serializer = RecallFacilityActionSerializer(action, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)