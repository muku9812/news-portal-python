from rest_framework.pagination import PageNumberPagination
from rest_framework import viewsets
from .models import Category
from .serializers import CategoryListSerializer, CategoryCreateSerializer, CategoryDetailSerializer

class CategoryPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()

    pagination_class = CategoryPagination

    def get_serializer_class(self):
        if self.action == 'list':
            return CategoryListSerializer
        if self.action in ['retrieve']:
            return CategoryDetailSerializer
        return CategoryCreateSerializer
