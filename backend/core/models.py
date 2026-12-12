import uuid
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: abstract = True

class User(AbstractUser, TimeStampedModel):
    class Role(models.TextChoices): CUSTOMER="customer","Customer"; ORGANIZER="organizer","Community Organizer"; STAFF="staff","Staff"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    def __str__(self): return self.username

class Community(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    locality = models.CharField(max_length=120)
    city = models.CharField(max_length=100, default="Delhi")
    state = models.CharField(max_length=100, default="Delhi")
    pincode = models.CharField(max_length=10, db_index=True)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="organized_communities")
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.name} ({self.pincode})"

class CustomerProfile(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    community = models.ForeignKey(Community, null=True, blank=True, on_delete=models.SET_NULL, related_name="members")
    default_address = models.TextField(blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    def __str__(self): return self.user.username

class MembershipPlan(TimeStampedModel):
    name = models.CharField(max_length=100, default="Annual Membership")
    amount = models.DecimalField(max_digits=9, decimal_places=2, default=Decimal("499.00"))
    validity_days = models.PositiveIntegerField(default=365)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Membership(TimeStampedModel):
    class Status(models.TextChoices): PENDING="pending","Pending"; ACTIVE="active","Active"; EXPIRED="expired","Expired"; CANCELLED="cancelled","Cancelled"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="memberships")
    plan = models.ForeignKey(MembershipPlan, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    auto_renew_consent = models.BooleanField(default=False)
    def is_current(self): return self.status == self.Status.ACTIVE and self.end_date and self.end_date > timezone.now()
    def __str__(self): return f"{self.user} - {self.status}"

class MembershipPayment(TimeStampedModel):
    membership = models.ForeignKey(Membership, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    provider = models.CharField(max_length=40, default="demo")
    provider_reference = models.CharField(max_length=120, unique=True)
    status = models.CharField(max_length=20, default="success")

class ProductCategory(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Product(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    name = models.CharField(max_length=180)
    brand = models.CharField(max_length=120, blank=True)
    sku = models.CharField(max_length=60, unique=True)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=30, default="pack")
    pack_size = models.CharField(max_length=60, blank=True)
    mrp = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    member_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    reference_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    image_url = models.URLField(blank=True)
    stock_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Cart(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
    def __str__(self): return f"Cart {self.user}"

class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    class Meta: unique_together = ("cart", "product")

class Order(TimeStampedModel):
    class Status(models.TextChoices): PENDING="pending","Pending"; CONFIRMED="confirmed","Confirmed"; PROCUREMENT="procurement","Procurement"; PACKING="packing","Packing"; DISPATCHED="dispatched","Dispatched"; DELIVERED="delivered","Delivered"; CANCELLED="cancelled","Cancelled"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=30, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    delivery_address = models.TextField()
    payment_status = models.CharField(max_length=20, default="pending")
    def save(self, *args, **kwargs):
        if not self.order_number: self.order_number = "CRC-" + uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)
    def __str__(self): return self.order_number

class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_name = models.CharField(max_length=180)
    sku = models.CharField(max_length=60)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

class ProcurementCycle(TimeStampedModel):
    class Status(models.TextChoices): DRAFT="draft","Draft"; OPEN="open","Open"; AGGREGATING="aggregating","Aggregating"; QUOTING="quoting","Quoting"; FINALIZED="finalized","Finalized"; CLOSED="closed","Closed"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    community = models.ForeignKey(Community, null=True, blank=True, on_delete=models.SET_NULL, related_name="cycles")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    def __str__(self): return self.name

class Supplier(TimeStampedModel):
    name = models.CharField(max_length=180)
    contact_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    gstin = models.CharField(max_length=15, blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class SupplierQuotation(TimeStampedModel):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="quotations")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    cycle = models.ForeignKey(ProcurementCycle, on_delete=models.CASCADE, related_name="quotations")
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_quantity = models.PositiveIntegerField(default=1)
    valid_until = models.DateField(null=True, blank=True)

class SupportTicket(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tickets")
    subject = models.CharField(max_length=180)
    message = models.TextField()
    status = models.CharField(max_length=20, default="open")
