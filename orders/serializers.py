from rest_framework import serializers
from .models import ORDER_STATUS_CHOICES


class OrderItemSerializer(serializers.Serializer):
    def to_representation(self, instance):
        return {
            'product':       str(instance.product.id) if instance.product else None,
            'product_name':  instance.product_name,
            'product_price': str(instance.product_price),
            'quantity':      instance.quantity,
            'subtotal':      str(round(instance.subtotal, 2)),
        }


class OrderSerializer(serializers.Serializer):
    def to_representation(self, instance):
        return {
            'id':           str(instance.id),
            'user_id':      instance.user_id,
            'total_amount': str(instance.total_amount),
            'status':       instance.status,
            'items':        [OrderItemSerializer().to_representation(i) for i in instance.items],
            'created_at':   instance.created_at.isoformat() if instance.created_at else None,
            'updated_at':   instance.updated_at.isoformat() if instance.updated_at else None,
        }


class PlaceOrderSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=100)

    def validate_user_id(self, value):
        if not value.strip():
            raise serializers.ValidationError("user_id cannot be blank.")
        return value.strip()


class UpdateOrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=list(ORDER_STATUS_CHOICES))
