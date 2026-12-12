from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import CommunityViewSet, PlanViewSet, MembershipViewSet, ProductViewSet, CartViewSet, OrderViewSet, ProcurementCycleViewSet, SavingsView
router=DefaultRouter()
router.register("communities",CommunityViewSet,basename="community")
router.register("memberships/plans",PlanViewSet,basename="membership-plan")
router.register("memberships",MembershipViewSet,basename="membership")
router.register("products",ProductViewSet,basename="product")
router.register("cart",CartViewSet,basename="cart")
router.register("orders",OrderViewSet,basename="order")
router.register("procurement/cycles",ProcurementCycleViewSet,basename="procurement-cycle")
urlpatterns=[path("savings/summary/",SavingsView.as_view()),path("",include(router.urls))]
