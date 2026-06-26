
from tortoise import fields
from tortoise.models import Model


class Users(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    phone = fields.CharField(max_length=100,null=True)
    additional_phone = fields.CharField(max_length=100,null=True)
    link = fields.TextField(null=True)
    deadline = fields.DatetimeField(null=True,default=None)
    user_id = fields.BigIntField(unique=True)
    status = fields.BooleanField(default=True,null=True)
    joined_at = fields.DatetimeField(auto_now_add=True)


    class Meta:
        table = "users"


class Products(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=150)
    picture = fields.CharField(max_length=255, null=True)
    price = fields.DecimalField(max_digits=12, decimal_places=2)
    day = fields.BigIntField()
    joined_at = fields.DatetimeField(auto_now_add=True)
    status = fields.BooleanField(default=True)

    class Meta:
        table = "products"


class Orders(Model):
    id = fields.IntField(pk=True)
    status = fields.BooleanField(default=True)
    payment_type = fields.CharField(max_length=50)
    order_status = fields.CharField(max_length=50, default="pending")
    name = fields.CharField(max_length=100)
    price  = fields.FloatField(default=0)
    link = fields.TextField(null=True)
    user_id = fields.BigIntField()
    day = fields.BigIntField()
    created_at = fields.DatetimeField(auto_now_add=True)



    class Meta:
        table = "orders"

