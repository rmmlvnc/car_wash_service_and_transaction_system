from django.db import models
from django.contrib.auth.models import User


class customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    firstname = models.CharField(max_length=255)
    middlename = models.CharField(max_length=255, blank=True)
    lastname = models.CharField(max_length=255)
    address  = models.CharField(max_length=255, blank=True)
    contactnumber = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.firstname} {self.lastname}"

    class Meta:
        ordering = ['lastname', 'firstname']


class service(models.Model):
    name        = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price       = models.DecimalField(max_digits=8, decimal_places=2)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (₱{self.price})"

    class Meta:
        ordering = ['name']


class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    customer      = models.ForeignKey(customer, on_delete=models.CASCADE, related_name='transactions')
    service       = models.ForeignKey(service,  on_delete=models.CASCADE, related_name='transactions')
    vehicle_plate = models.CharField(max_length=20)
    vehicle_type  = models.CharField(max_length=50, blank=True)
    amount        = models.DecimalField(max_digits=8, decimal_places=2)
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    date          = models.DateTimeField(auto_now_add=True)
    notes         = models.TextField(blank=True)

    def __str__(self):
        return f"#{self.pk} — {self.customer} | {self.service.name} | {self.date.strftime('%Y-%m-%d')}"

    class Meta:
        ordering = ['-date']