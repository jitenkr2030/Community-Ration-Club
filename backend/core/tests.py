from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from .models import MembershipPlan, Membership
class BasicApiTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user(username="testuser",password="StrongPass@123")
        plan=MembershipPlan.objects.create(name="Annual",amount=499,validity_days=365)
        now=timezone.now(); Membership.objects.create(user=self.user,plan=plan,status="active",start_date=now,end_date=now+timedelta(days=365))
        self.client=APIClient(); self.client.force_authenticate(self.user)
    def test_health(self):
        response=APIClient().get("/api/v1/health/"); self.assertEqual(response.status_code,200)
    def test_membership_current(self):
        response=self.client.get("/api/v1/memberships/current/"); self.assertEqual(response.status_code,200); self.assertEqual(response.data["status"],"active")
