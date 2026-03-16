from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import CartItem
from .serializers import CartItemSerializer, CartItemUpdateSerializer
from products.models import Product


def get_cart_item_or_404(pk):
    try:
        return CartItem.objects.get(id=pk), None
    except (CartItem.DoesNotExist, Exception):
        return None, Response({"error": "Cart item not found."}, status=status.HTTP_404_NOT_FOUND)


def get_product_or_404(pk):
    try:
        return Product.objects.get(id=pk), None
    except (Product.DoesNotExist, Exception):
        return None, Response({"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND)


class CartView(APIView):
    """
    GET  /api/cart/?user_id=<uid>   View full cart with totals
    POST /api/cart/                 Add product to cart (or increase qty)
    """

    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response({"error": "user_id query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)

        # select_related equivalent — MongoEngine auto-fetches ReferenceField on access
        items = CartItem.objects.filter(user_id=user_id).select_related()
        serialized  = CartItemSerializer(items, many=True)
        grand_total = round(sum(i.subtotal for i in items), 2)

        return Response({
            "user_id":     user_id,
            "items":       serialized.data,
            "total_items": items.count(),
            "grand_total": str(grand_total),
        })

    def post(self, request):
        user_id    = request.data.get('user_id', '').strip()
        product_id = request.data.get('product', '').strip()
        try:
            quantity = int(request.data.get('quantity', 1))
        except (ValueError, TypeError):
            return Response({"error": "quantity must be an integer."}, status=status.HTTP_400_BAD_REQUEST)

        if not user_id or not product_id:
            return Response({"error": "user_id and product are required."}, status=status.HTTP_400_BAD_REQUEST)

        if quantity < 1:
            return Response({"error": "quantity must be at least 1."}, status=status.HTTP_400_BAD_REQUEST)

        product, err = get_product_or_404(product_id)
        if err:
            return err

        if not product.is_in_stock(quantity):
            return Response(
                {"error": f"Insufficient stock. Only {product.stock_quantity} unit(s) available."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check if already in cart — update qty instead of duplicate
        existing = CartItem.objects(user_id=user_id, product=product).first()

        if existing:
            new_qty = existing.quantity + quantity
            if not product.is_in_stock(new_qty):
                addable = product.stock_quantity - existing.quantity
                return Response(
                    {"error": f"Cannot add {quantity} more. Only {addable} additional unit(s) available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            existing.quantity = new_qty
            existing.save()
            return Response(
                {"message": "Cart item quantity updated.", "data": CartItemSerializer(existing).data},
                status=status.HTTP_200_OK,
            )

        cart_item = CartItem(user_id=user_id, product=product, quantity=quantity)
        cart_item.save()
        return Response(
            {"message": "Product added to cart.", "data": CartItemSerializer(cart_item).data},
            status=status.HTTP_201_CREATED,
        )


class CartItemDetailView(APIView):
    """
    PATCH  /api/cart/<id>/   Update quantity
    DELETE /api/cart/<id>/   Remove item
    """

    def patch(self, request, pk):
        cart_item, err = get_cart_item_or_404(pk)
        if err:
            return err

        ser = CartItemUpdateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        new_qty = ser.validated_data['quantity']

        if not cart_item.product.is_in_stock(new_qty):
            return Response(
                {"error": f"Insufficient stock. Only {cart_item.product.stock_quantity} unit(s) available."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart_item.quantity = new_qty
        cart_item.save()
        return Response({"message": "Cart item updated.", "data": CartItemSerializer(cart_item).data})

    def delete(self, request, pk):
        cart_item, err = get_cart_item_or_404(pk)
        if err:
            return err
        name = cart_item.product.name
        cart_item.delete()
        return Response({"message": f"'{name}' removed from cart."}, status=status.HTTP_200_OK)
