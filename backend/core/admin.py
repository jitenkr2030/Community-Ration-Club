from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import *
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets=BaseUserAdmin.fieldsets + (("Community Ration Club",{"fields":("phone","role")}),)
    list_display=("username","email","phone","role","is_staff","is_active")
    list_filter=("role","is_staff","is_active")
for model in [Community,CustomerProfile,MembershipPlan,Membership,MembershipPayment,ProductCategory,Product,Cart,CartItem,Order,OrderItem,ProcurementCycle,Supplier,SupplierQuotation,SupportTicket]:
    admin.site.register(model)
