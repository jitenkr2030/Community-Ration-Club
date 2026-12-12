from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Sum, F
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from .models import *
from .serializers import *
from .permissions import HasActiveMembership
User=get_user_model()
class HealthView(APIView):
    permission_classes=[permissions.AllowAny]
    def get(self,request): return Response({"status":"ok","service":"Community Ration Club API"})
class RegisterView(generics.CreateAPIView): queryset=User.objects.all(); serializer_class=RegisterSerializer; permission_classes=[permissions.AllowAny]
class MeView(APIView):
    def get(self,request):
        data=UserSerializer(request.user).data
        profile=getattr(request.user,"profile",None)
        data["community"]=CommunitySerializer(profile.community).data if profile and profile.community else None
        return Response(data)
class CommunityViewSet(viewsets.ReadOnlyModelViewSet): queryset=Community.objects.filter(is_active=True); serializer_class=CommunitySerializer; permission_classes=[permissions.AllowAny]
class PlanViewSet(viewsets.ReadOnlyModelViewSet): queryset=MembershipPlan.objects.filter(is_active=True); serializer_class=PlanSerializer; permission_classes=[permissions.AllowAny]
class MembershipViewSet(viewsets.ViewSet):
    def list(self,request): return Response(MembershipSerializer(Membership.objects.filter(user=request.user).select_related("plan").order_by("-created_at"),many=True).data)
    @action(detail=False,methods=["get"],url_path="current")
    def current(self,request):
        membership=Membership.objects.filter(user=request.user,status=Membership.Status.ACTIVE,end_date__gt=timezone.now()).select_related("plan").first()
        return Response(MembershipSerializer(membership).data if membership else None)
    @action(detail=False,methods=["post"],url_path="activate-demo")
    def activate_demo(self,request):
        if not settings.DEBUG: return Response({"detail":"Demo payment activation is disabled."},status=403)
        plan=MembershipPlan.objects.filter(is_active=True).first()
        if not plan: return Response({"detail":"No active plan configured."},status=400)
        Membership.objects.filter(user=request.user,status=Membership.Status.ACTIVE).update(status=Membership.Status.EXPIRED)
        start=timezone.now(); membership=Membership.objects.create(user=request.user,plan=plan,status=Membership.Status.ACTIVE,start_date=start,end_date=start+timedelta(days=plan.validity_days),auto_renew_consent=False)
        MembershipPayment.objects.create(membership=membership,amount=plan.amount,provider="demo",provider_reference="DEMO-"+str(membership.id),status="success")
        return Response(MembershipSerializer(membership).data,status=201)
class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=Product.objects.filter(is_active=True,category__is_active=True).select_related("category")
    serializer_class=ProductSerializer; permission_classes=[permissions.IsAuthenticated,HasActiveMembership]
    search_fields=["name","brand","sku"]; ordering_fields=["name","member_price"]
    def get_queryset(self):
        qs=super().get_queryset(); category=self.request.query_params.get("category")
        return qs.filter(category__slug=category) if category else qs
    @action(detail=False,methods=["get"],permission_classes=[permissions.AllowAny])
    def categories(self,request): return Response(CategorySerializer(ProductCategory.objects.filter(is_active=True),many=True).data)
class CartViewSet(viewsets.ViewSet):
    permission_classes=[permissions.IsAuthenticated,HasActiveMembership]
    def list(self,request):
        cart,_=Cart.objects.get_or_create(user=request.user); return Response(CartSerializer(cart).data)
    def create(self,request):
        cart,_=Cart.objects.get_or_create(user=request.user)
        serializer=CartItemSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        item=serializer.save(cart=cart); return Response(CartItemSerializer(item).data,status=201)
    @action(detail=False,methods=["post"],url_path="items")
    def add_item(self,request): return self.create(request)
    @action(detail=False,methods=["patch","delete"],url_path=r"items/(?P<item_id>[^/.]+)")
    def update_item(self,request,item_id=None):
        item=CartItem.objects.filter(cart__user=request.user,id=item_id).first()
        if not item: return Response({"detail":"Cart item not found."},status=404)
        if request.method=="DELETE": item.delete(); return Response(status=204)
        qty=request.data.get("quantity")
        try: qty=int(qty)
        except (TypeError,ValueError): raise ValidationError({"quantity":"Enter a valid integer."})
        if qty<1 or qty>100: raise ValidationError({"quantity":"Quantity must be between 1 and 100."})
        item.quantity=qty; item.save(update_fields=["quantity","updated_at"]); return Response(CartItemSerializer(item).data)
class OrderViewSet(viewsets.ModelViewSet):
    permission_classes=[permissions.IsAuthenticated]
    http_method_names=["get","post","head","options"]
    def get_queryset(self): return Order.objects.filter(user=self.request.user).prefetch_related("items").order_by("-created_at")
    def get_serializer_class(self): return OrderCreateSerializer if self.action=="create" else OrderSerializer
    def create(self,request,*args,**kwargs):
        if not Membership.objects.filter(user=request.user,status="active",end_date__gt=timezone.now()).exists(): return Response({"detail":"Active membership required."},status=403)
        serializer=self.get_serializer(data=request.data); serializer.is_valid(raise_exception=True); order=serializer.save()
        return Response(OrderSerializer(order).data,status=201)
class ProcurementCycleViewSet(viewsets.ReadOnlyModelViewSet): queryset=ProcurementCycle.objects.filter(status__in=["open","aggregating","quoting","finalized"]); serializer_class=ProcurementCycleSerializer; permission_classes=[permissions.IsAuthenticated]
class SavingsView(APIView):
    def get(self,request):
        orders=Order.objects.filter(user=request.user,status="delivered")
        total=Decimal("0.00")
        for item in OrderItem.objects.filter(order__in=orders).select_related("product"):
            reference=item.product.reference_price or item.product.mrp
            total += max(reference-item.unit_price,Decimal("0"))*item.quantity
        return Response({"gross_comparable_savings":str(total),"delivered_orders":orders.count(),"note":"Illustrative comparison based on configured reference prices; not a guaranteed saving."})
