from rest_framework import status, viewsets, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action

from django_filters.rest_framework import DjangoFilterBackend

from .serializers import RoomCreateSerializer, RoomSerializer
from .permissions import IsOwnerOrReadOnly
from .paginations import DefaultPagination
from ...models import Room


class RoomViewset(viewsets.ModelViewSet):
    queryset = Room.objects.select_related("owner").prefetch_related("amenities").all()
    serializer_class = RoomSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    pagination_class = DefaultPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["amenities", "owner", "permitted_guests"]
    search_fields = ["name", "owner__name", "permitted_guests"]
    ordering_fields = ["pay_per_night", "permitted_guests", "created_date"]

    def get_permissions(self):
        permission_classes = {
            'list': [IsOwnerOrReadOnly],                 
            'retrieve': [IsAuthenticated],              
            'create': [IsAuthenticated],
            'update': [IsAuthenticated, IsOwnerOrReadOnly],
            'partial_update': [IsAuthenticated, IsOwnerOrReadOnly],
            'destroy': [IsAuthenticated, IsOwnerOrReadOnly],
        }
        
        classes = permission_classes.get(self.action, [IsAuthenticated])
        return [permission() for permission in classes]

    def get_serializer_class(self):
        if self.action == "create":
            return RoomCreateSerializer
        return RoomSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
