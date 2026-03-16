from rest_framework import serializers
from products.serializers import ProductSerializer


class CartItemSerializer(serializers.Serializer):
    id             = serializers.CharField(read_only=True)
    user_id        = serializers.CharField()
    product        = serializers.CharField()          # product id (write)
    product_detail = serializers.SerializerMethodField()
    quantity       = serializers.IntegerField(min_value=1)
    subtotal       = serializers.SerializerMethodField()
    added_at       = serializers.DateTimeField(read_only=True)

    def get_product_detail(self, obj):
        if hasattr(obj, 'product') and obj.product:
            return ProductSerializer(obj.product).data
        return None

    def get_subtotal(self, obj):
        return str(round(obj.subtotal, 2))

    def to_representation(self, instance):
        return {
            'id':             str(instance.id),
            'user_id':        instance.user_id,
            'product':        str(instance.product.id),
            'product_detail': ProductSerializer(instance.product).data,
            'quantity':       instance.quantity,
            'subtotal':       str(round(instance.subtotal, 2)),
            'added_at':       instance.added_at.isoformat() if instance.added_at else None,
        }


class CartItemUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
