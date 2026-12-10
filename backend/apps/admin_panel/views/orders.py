from django.db.models import Q
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from core.permissions import IsAdmin

from ..serializers import AdminOrderSerializer, AdminUpdateStatusSerializer


class AdminOrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminOrderSerializer

    def get_queryset(self):
        queryset = (
            Order.objects.select_related("user")
            .prefetch_related("items__product")
            .order_by("-created_at")
        )

        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        search = self.request.query_params.get("search")
        if search:
            matching_ids = [
                int(value)
                for value in search.split()
                if value.isdigit()
            ]
            query = (
                Q(user__email__icontains=search)
                | Q(user__first_name__icontains=search)
                | Q(user__last_name__icontains=search)
            )
            if matching_ids:
                query |= Q(id__in=matching_ids)
            queryset = queryset.filter(query)

        return queryset


class AdminOrderDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request, order_id):
        order = (
            Order.objects.select_related("user")
            .prefetch_related("items__product")
            .filter(id=order_id)
            .first()
        )

        if order is None:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(AdminOrderSerializer(order).data)


class AdminOrderStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, order_id):
        order = Order.objects.filter(id=order_id).first()

        if order is None:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AdminUpdateStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order.status = serializer.validated_data["status"]
        order.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "message": "Order status updated successfully.",
                "order": AdminOrderSerializer(order).data,
            },
            status=status.HTTP_200_OK,
        )


class AdminCancelOrderView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, order_id):
        order = Order.objects.filter(id=order_id).first()

        if order is None:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if order.status in ["shipped", "delivered"]:
            return Response(
                {"error": "Cannot cancel shipped or delivered orders"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "message": "Order cancelled successfully.",
                "order": AdminOrderSerializer(order).data,
            },
            status=status.HTTP_200_OK,
        )
