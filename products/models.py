import mongoengine as me
from datetime import datetime, timezone


CATEGORY_CHOICES = (
    'electronics',
    'clothing',
    'books',
    'home',
    'sports',
    'other',
)


class Product(me.Document):
    """
    MongoDB collection: product
    ORM-style field declarations via MongoEngine.
    """
    name           = me.StringField(required=True, max_length=255)
    description    = me.StringField(default='')
    price          = me.DecimalField(required=True, precision=2, force_string=False)
    stock_quantity = me.IntField(required=True, min_value=0, default=0)
    category       = me.StringField(
        required=True,
        choices=CATEGORY_CHOICES,
        default='other',
    )
    created_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))
    updated_at = me.DateTimeField(default=lambda: datetime.now(timezone.utc))

    meta = {
        'collection': 'products',
        'ordering':   ['-created_at'],
        'indexes':    ['name', 'category'],
    }

    def __str__(self):
        return f"{self.name} (₹{self.price})"

    def is_in_stock(self, quantity: int = 1) -> bool:
        return self.stock_quantity >= quantity

    def save(self, *args, **kwargs):
        self.updated_at = datetime.now(timezone.utc)
        return super().save(*args, **kwargs)
