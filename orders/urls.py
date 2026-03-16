from django.urls import path
from .views import PlaceOrderView, OrderHistoryView, OrderDetailView, UpdateOrderStatusView

urlpatterns = [
    path('',              OrderHistoryView.as_view(),      name='order-history'),
    path('place/',        PlaceOrderView.as_view(),         name='place-order'),
    path('<str:pk>/',     OrderDetailView.as_view(),        name='order-detail'),
    path('<str:pk>/status/', UpdateOrderStatusView.as_view(), name='update-order-status'),
]
