from rest_framework.permissions import BasePermission
from django.utils import timezone
from .models import Membership
class HasActiveMembership(BasePermission):
    message = "An active Community Ration Club membership is required to shop."
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated: return False
        return Membership.objects.filter(user=request.user,status=Membership.Status.ACTIVE,end_date__gt=timezone.now()).exists()
