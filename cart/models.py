import mongoengine as me
from datetime import datetime, timezone
from products.models import Product


class CartItem(me.Document):
    """
    MongoDB collection: cart_items
    One document per (user_id, product) pair.
    Uses ReferenceField — ORM-style FK to Product document.
    """
    user_id  = me.StringField(required=True, max_length=100)
    product  = me.ReferenceField(Product, required=True, reverse_delete_rule=me.CASCADE)
    quantity = me.IntField(required=True, min_value=1, default=1)
    added_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))

    meta = {
        'collection': 'cart_items',
        'ordering':   ['-added_at'],
        'indexes':    [
            {'fields': ['user_id', 'product'], 'unique': True},
        ],
    }

    def __str__(self):
        return f"Cart({self.user_id}) – {self.product.name} ×{self.quantity}"

    @property
    def subtotal(self):
        return float(self.product.price) * self.quantity
