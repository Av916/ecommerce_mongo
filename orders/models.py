import mongoengine as me
from datetime import datetime, timezone
from products.models import Product


ORDER_STATUS_CHOICES = ('pending', 'completed', 'cancelled')


class OrderItem(me.EmbeddedDocument):
    """
    Embedded document inside Order.
    Price and name are snapshotted at purchase time — future product
    edits never affect historical order data.
    Also stores a ReferenceField to the original product (nullable).
    """
    product       = me.ReferenceField(Product, null=True)
    product_name  = me.StringField(required=True)    # snapshot
    product_price = me.DecimalField(required=True, precision=2, force_string=False)  # snapshot
    quantity      = me.IntField(required=True, min_value=1)

    @property
    def subtotal(self):
        return float(self.product_price) * self.quantity


class Order(me.Document):
    """
    MongoDB collection: orders
    Items are stored as an EmbeddedDocumentListField — no JOIN needed.
    """
    user_id      = me.StringField(required=True, max_length=100)
    total_amount = me.DecimalField(required=True, precision=2, force_string=False)
    status       = me.StringField(
        required=True,
        choices=ORDER_STATUS_CHOICES,
        default='pending',
    )
    items      = me.EmbeddedDocumentListField(OrderItem)
    created_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    updated_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))

    meta = {
        'collection': 'orders',
        'ordering':   ['-created_at'],
        'indexes':    ['user_id', 'status'],
    }

    def __str__(self):
        return f"Order#{self.id} – {self.user_id} – {self.status}"

    def save(self, *args, **kwargs):
        self.updated_at = datetime.now(timezone.utc)
        return super().save(*args, **kwargs)
