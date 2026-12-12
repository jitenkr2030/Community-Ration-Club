from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import (CustomerProfile, Community, MembershipPlan, Membership, ProductCategory, Product, Cart, CartItem, Order, OrderItem, ProcurementCycle)
User=get_user_model()
class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True, validators=[validate_password])
    class Meta: model=User; fields=("id","username","password","email","phone","first_name","last_name")
    def create(self, validated_data):
        password=validated_data.pop("password")
        user=User(**validated_data); user.set_password(password); user.save()
        CustomerProfile.objects.get_or_create(user=user)
        return user
class UserSerializer(serializers.ModelSerializer):
    class Meta: model=User; fields=("id","username","email","phone","first_name","last_name","role")
class CommunitySerializer(serializers.ModelSerializer):
    class Meta: model=Community; fields=("id","name","locality","city","state","pincode")
class PlanSerializer(serializers.ModelSerializer):
    class Meta: model=MembershipPlan; fields=("id","name","amount","validity_days","description")
class MembershipSerializer(serializers.ModelSerializer):
    plan=PlanSerializer(read_only=True)
    class Meta: model=Membership; fields=("id","plan","status","start_date","end_date","auto_renew_consent")
class CategorySerializer(serializers.ModelSerializer):
    class Meta: model=ProductCategory; fields=("id","name","slug")
class ProductSerializer(serializers.ModelSerializer):
    category=CategorySerializer(read_only=True)
    savings_amount=serializers.SerializerMethodField()
    class Meta: model=Product; fields=("id","name","brand","sku","description","unit","pack_size","mrp","member_price","reference_price","image_url","stock_quantity","category","savings_amount")
    def get_savings_amount(self,obj):
        ref=obj.reference_price or obj.mrp
        return max(ref-obj.member_price,0)
class CartItemSerializer(serializers.ModelSerializer):
    product=ProductSerializer(read_only=True)
    product_id=serializers.UUIDField(write_only=True)
    line_total=serializers.SerializerMethodField()
    class Meta: model=CartItem; fields=("id","product","product_id","quantity","line_total")
    def get_line_total(self,obj): return obj.product.member_price*obj.quantity
    def create(self,validated_data):
        product_id=validated_data.pop("product_id")
        item,created=CartItem.objects.get_or_create(cart=validated_data["cart"],product_id=product_id,defaults={"quantity":validated_data["quantity"]})
        if not created: item.quantity += validated_data["quantity"]; item.save(update_fields=["quantity","updated_at"])
        return item
class CartSerializer(serializers.ModelSerializer):
    items=CartItemSerializer(many=True,read_only=True)
    subtotal=serializers.SerializerMethodField()
    class Meta: model=Cart; fields=("id","items","subtotal")
    def get_subtotal(self,obj): return sum((i.product.member_price*i.quantity for i in obj.items.select_related("product")),start=0)
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta: model=OrderItem; fields=("product_name","sku","quantity","unit_price","line_total")
class OrderSerializer(serializers.ModelSerializer):
    items=OrderItemSerializer(many=True,read_only=True)
    class Meta: model=Order; fields=("id","order_number","status","subtotal","delivery_fee","tax_amount","total","delivery_address","payment_status","created_at","items")
class OrderCreateSerializer(serializers.Serializer):
    delivery_address=serializers.CharField(max_length=1000)
    def create(self,validated_data):
        user=self.context["request"].user
        cart=Cart.objects.prefetch_related("items__product").get(user=user)
        items=list(cart.items.all())
        if not items: raise serializers.ValidationError("Your cart is empty.")
        subtotal=sum((x.product.member_price*x.quantity for x in items),start=0)
        delivery=0 if subtotal>=999 else 40
        with transaction.atomic():
            order=Order.objects.create(user=user,delivery_address=validated_data["delivery_address"],subtotal=subtotal,delivery_fee=delivery,total=subtotal+delivery)
            OrderItem.objects.bulk_create([OrderItem(order=order,product=x.product,product_name=x.product.name,sku=x.product.sku,quantity=x.quantity,unit_price=x.product.member_price,line_total=x.product.member_price*x.quantity) for x in items])
            cart.items.all().delete()
        return order
class ProcurementCycleSerializer(serializers.ModelSerializer):
    class Meta: model=ProcurementCycle; fields=("id","name","community","starts_at","ends_at","status")
