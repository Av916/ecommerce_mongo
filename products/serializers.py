from rest_framework import serializers
from .models import CATEGORY_CHOICES


class ProductSerializer(serializers.Serializer):
    id             = serializers.CharField(read_only=True)
    name           = serializers.CharField(max_length=255)
    description    = serializers.CharField(required=False, allow_blank=True, default='')
    price          = serializers.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = serializers.IntegerField(min_value=0)
    category       = serializers.ChoiceField(choices=CATEGORY_CHOICES, default='other')
    created_at     = serializers.DateTimeField(read_only=True)
    updated_at     = serializers.DateTimeField(read_only=True)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value

    def to_representation(self, instance):
        # Works for both MongoEngine Document objects and plain dicts
        if hasattr(instance, 'id'):
            return {
                'id':             str(instance.id),
                'name':           instance.name,
                'description':    instance.description,
                'price':          str(instance.price),
                'stock_quantity': instance.stock_quantity,
                'category':       instance.category,
                'created_at':     instance.created_at.isoformat() if instance.created_at else None,
                'updated_at':     instance.updated_at.isoformat() if instance.updated_at else None,
            }
        return super().to_representation(instance)


class ProductUpdateSerializer(serializers.Serializer):
    name           = serializers.CharField(max_length=255, required=False)
    description    = serializers.CharField(required=False, allow_blank=True)
    price          = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    stock_quantity = serializers.IntegerField(min_value=0, required=False)
    category       = serializers.ChoiceField(choices=CATEGORY_CHOICES, required=False)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value
