from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from core.models import *
class Command(BaseCommand):
    help="Create sample CRC data and a demo login."
    def handle(self,*args,**kwargs):
        User=get_user_model()
        user,created=User.objects.get_or_create(username="demo",defaults={"email":"demo@example.com","first_name":"Demo","phone":"9999999999"})
        if created: user.set_password("Demo@12345"); user.save()
        profile,_=CustomerProfile.objects.get_or_create(user=user)
        community,_=Community.objects.get_or_create(slug="sagar-pur",defaults={"name":"Sagar Pur Community","locality":"Sagar Pur","pincode":"110046"})
        profile.community=community; profile.save()
        plan,_=MembershipPlan.objects.get_or_create(name="Annual Membership",defaults={"amount":Decimal("499.00"),"validity_days":365,"description":"Members-only grocery purchasing access for 365 days."})
        if not Membership.objects.filter(user=user,status="active",end_date__gt=timezone.now()).exists():
            now=timezone.now(); Membership.objects.create(user=user,plan=plan,status="active",start_date=now,end_date=now+timedelta(days=365))
        categories=[("Rice & Grains","rice-grains"),("Flour & Atta","flour-atta"),("Pulses & Dal","pulses-dal"),("Cooking Essentials","cooking-essentials"),("Daily Essentials","daily-essentials")]
        cats={slug:ProductCategory.objects.get_or_create(slug=slug,defaults={"name":name})[0] for name,slug in categories}
        products=[("Premium Basmati Rice 5 kg","CRC-RICE-005","rice-grains","pack","5 kg",Decimal("520"),Decimal("475")),("Daily Rice 10 kg","CRC-RICE-010","rice-grains","pack","10 kg",Decimal("620"),Decimal("575")),("Wheat Atta 10 kg","CRC-ATTA-010","flour-atta","pack","10 kg",Decimal("480"),Decimal("445")),("Toor Dal 1 kg","CRC-DAL-TOOR","pulses-dal","pack","1 kg",Decimal("180"),Decimal("165")),("Chana Dal 1 kg","CRC-DAL-CHANA","pulses-dal","pack","1 kg",Decimal("110"),Decimal("99")),("Mustard Oil 1 L","CRC-OIL-MUSTARD","cooking-essentials","bottle","1 L",Decimal("175"),Decimal("159")),("Sugar 5 kg","CRC-SUGAR-005","daily-essentials","pack","5 kg",Decimal("250"),Decimal("230")),("Iodised Salt 1 kg","CRC-SALT-001","daily-essentials","pack","1 kg",Decimal("28"),Decimal("24"))]
        for name,sku,cat,unit,size,mrp,price in products:
            Product.objects.get_or_create(sku=sku,defaults={"name":name,"category":cats[cat],"unit":unit,"pack_size":size,"mrp":mrp,"member_price":price,"reference_price":mrp,"stock_quantity":100})
        self.stdout.write(self.style.SUCCESS("Demo data ready. Login: demo / Demo@12345"))
