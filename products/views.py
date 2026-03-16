from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from mongoengine.queryset.visitor import Q

from .models import Product
from .serializers import ProductSerializer, ProductUpdateSerializer


def get_product_or_404(pk):
    try:
        return Product.objects.get(id=pk), None
    except (Product.DoesNotExist, Exception):
        return None, Response({"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND)


class ProductListCreateView(APIView):
    """
    GET  /api/products/   ?search= ?category= ?ordering=price|-price|created_at
    POST /api/products/
    """

    def get(self, request):
        qs = Product.objects.all()

        # Filter by category
        category = request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)

        # Search across name, description, category
        search = request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search) |
                Q(category__icontains=search)
            )

        # Ordering (e.g. ?ordering=price or ?ordering=-price)
        ordering = request.query_params.get('ordering', '-created_at')
        qs = qs.order_by(ordering)

        serializer = ProductSerializer(qs, many=True)
        return Response({"count": qs.count(), "results": serializer.data})

    def post(self, request):
        ser = ProductSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        product = Product(
            name           = d['name'],
            description    = d.get('description', ''),
            price          = d['price'],
            stock_quantity = d['stock_quantity'],
            category       = d.get('category', 'other'),
        )
        product.save()
        return Response(
            {"message": "Product created successfully.", "data": ProductSerializer(product).data},
            status=status.HTTP_201_CREATED,
        )


class ProductDetailView(APIView):
    """
    GET    /api/products/<id>/
    PUT    /api/products/<id>/
    PATCH  /api/products/<id>/
    DELETE /api/products/<id>/
    """

    def get(self, request, pk):
        product, err = get_product_or_404(pk)
        return err or Response(ProductSerializer(product).data)

    def put(self, request, pk):
        product, err = get_product_or_404(pk)
        if err:
            return err
        ser = ProductSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        product.name           = d['name']
        product.description    = d.get('description', '')
        product.price          = d['price']
        product.stock_quantity = d['stock_quantity']
        product.category       = d.get('category', 'other')
        product.save()
        return Response({"message": "Product updated successfully.", "data": ProductSerializer(product).data})

    def patch(self, request, pk):
        product, err = get_product_or_404(pk)
        if err:
            return err
        ser = ProductUpdateSerializer(data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        for field, value in ser.validated_data.items():
            setattr(product, field, value)
        product.save()
        return Response({"message": "Product updated successfully.", "data": ProductSerializer(product).data})

    def delete(self, request, pk):
        product, err = get_product_or_404(pk)
        if err:
            return err
        name = product.name
        product.delete()
        return Response({"message": f"Product '{name}' deleted successfully."}, status=status.HTTP_200_OK)
