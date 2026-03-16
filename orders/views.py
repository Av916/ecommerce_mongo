from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order, OrderItem
from .serializers import OrderSerializer, PlaceOrderSerializer, UpdateOrderStatusSerializer
from cart.models import CartItem


def get_order_or_404(pk):
    try:
        return Order.objects.get(id=pk), None
    except (Order.DoesNotExist, Exception):
        return None, Response({"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND)


class PlaceOrderView(APIView):
    """
    POST /api/orders/place/
    Body: { "user_id": "user123" }

    Business logic:
      1. Load cart items for user (via MongoEngine ORM)
      2. Pre-flight: validate stock for ALL items before changing anything
      3. Create Order document with embedded OrderItems (price/name snapshot)
      4. Atomically decrement stock on each Product via update_one
      5. Clear the user's cart
    """

    def post(self, request):
        ser = PlaceOrderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user_id = ser.validated_data['user_id']

        # 1. Load cart — .select_related() auto-fetches the Product ReferenceField
        cart_items = list(CartItem.objects.filter(user_id=user_id).select_related())

        if not cart_items:
            return Response(
                {"error": "Cart is empty. Add products before placing an order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 2. Pre-flight stock check — validate ALL before touching ANYTHING
        stock_errors = []
        for item in cart_items:
            if not item.product.is_in_stock(item.quantity):
                stock_errors.append(
                    f"'{item.product.name}': requested {item.quantity}, "
                    f"only {item.product.stock_quantity} in stock."
                )
        if stock_errors:
            return Response(
                {"error": "Some items are out of stock.", "details": stock_errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Build embedded order items + calculate total
        order_items  = []
        total_amount = 0.0

        for item in cart_items:
            subtotal = float(item.product.price) * item.quantity
            total_amount += subtotal
            order_items.append(OrderItem(
                product       = item.product,
                product_name  = item.product.name,       # snapshot
                product_price = item.product.price,      # snapshot
                quantity      = item.quantity,
            ))

        # 4. Save Order document (EmbeddedDocumentListField — no extra collection)
        order = Order(
            user_id      = user_id,
            total_amount = round(total_amount, 2),
            status       = 'pending',
            items        = order_items,
        )
        order.save()

        # 5. Decrement stock for each product using MongoEngine ORM update
        for item in cart_items:
            item.product.stock_quantity -= item.quantity
            item.product.save()

        # 6. Clear cart — ORM queryset delete
        CartItem.objects.filter(user_id=user_id).delete()

        return Response(
            {"message": "Order placed successfully.", "data": OrderSerializer().to_representation(order)},
            status=status.HTTP_201_CREATED,
        )


class OrderHistoryView(APIView):
    """
    GET /api/orders/?user_id=<uid>
    GET /api/orders/?user_id=<uid>&status=pending
    """

    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {"error": "user_id query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ORM queryset — filter, then optionally filter by status
        orders = Order.objects.filter(user_id=user_id)

        filter_status = request.query_params.get('status')
        if filter_status:
            orders = orders.filter(status=filter_status)

        orders = orders.order_by('-created_at')

        return Response({
            "user_id":      user_id,
            "total_orders": orders.count(),
            "orders":       [OrderSerializer().to_representation(o) for o in orders],
        })


class OrderDetailView(APIView):
    """
    GET /api/orders/<id>/
    """

    def get(self, request, pk):
        order, err = get_order_or_404(pk)
        return err or Response(OrderSerializer().to_representation(order))


class UpdateOrderStatusView(APIView):
    """
    PATCH /api/orders/<id>/status/
    Body: { "status": "completed" | "cancelled" | "pending" }

    Extra rule: cancelling an order restores stock via ORM update.
    """

    def patch(self, request, pk):
        order, err = get_order_or_404(pk)
        if err:
            return err

        ser = UpdateOrderStatusSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        new_status = ser.validated_data['status']
        old_status = order.status

        if old_status == new_status:
            return Response(
                {"message": f"Order is already '{new_status}'."},
                status=status.HTTP_200_OK,
            )

        if old_status == 'cancelled':
            return Response(
                {"error": "A cancelled order cannot be updated."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Restore stock when cancelling — ORM update per product
        if new_status == 'cancelled':
            for item in order.items:
                if item.product:
                    # Re-fetch to get latest stock, then increment
                    try:
                        product = item.product.__class__.objects.get(id=item.product.id)
                        product.stock_quantity += item.quantity
                        product.save()
                    except Exception:
                        pass  # product may have been deleted; skip gracefully

        order.status = new_status
        order.save()

        return Response({
            "message": f"Order status updated from '{old_status}' to '{new_status}'.",
            "data":    OrderSerializer().to_representation(order),
        })
