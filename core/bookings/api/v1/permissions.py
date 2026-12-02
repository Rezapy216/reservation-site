from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    Assumes the model instance has an `owner` attribute.
    """

    def has_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        # if request.method in permissions.SAFE_METHODS:
        #     return True

        # User must be a superuser or admin
        if request.user.is_superuser or request.user.is_staff:
            return True
        else:
            return False


class IsBookingGuest(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.guest == request.user


class IsRoomOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.room.owner == request.user
