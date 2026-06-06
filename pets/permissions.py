from rest_framework import permissions

class IsCustomAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and getattr(request.user, "user_role", "") == "admin")
