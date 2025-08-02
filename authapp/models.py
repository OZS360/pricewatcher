from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    otp_secret = models.CharField(max_length=32, default='')
    failed_attempts = models.IntegerField(default=0)
    lockout_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username

class Component(models.Model):
    CATEGORY_CHOICES = [
        ('CPU', 'CPU'),
        ('GPU', 'GPU'),
        ('RAM', 'Memory'),
        ('SSD_M2', 'SSD / M.2'),       # SSD / M.2用に追加
        ('HDD', 'HDD'),
        ('MB', 'Motherboard'),
        ('PSU', 'Power Supply'),
        ('CASE', 'PC Case'),           # PCケース用に追加
        ('CPU_FAN', 'CPU Fan'),        # CPUファン用に追加
        ('OTHER', 'Other'),
    ]
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default='OTHER')
    name = models.CharField(max_length=200)
    maker = models.CharField(max_length=100)
    release_date = models.DateField(null=True, blank=True)
    def __str__(self):
        return self.name




class PCBuild(models.Model):
    name = models.CharField(max_length=100)
    cpu = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_cpu')
    gpu = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_gpu')
    memory = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_memory')
    motherboard = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_motherboard')
    power = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_power')

    # ここに追加
    pc_case = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_pc_case')
    ssd_m2 = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_ssd_m2')
    cpu_fan = models.ForeignKey(Component, on_delete=models.SET_NULL, null=True, related_name='pcbuild_cpu_fan')

class Price(models.Model):
    component = models.ForeignKey(Component, on_delete=models.CASCADE, related_name='prices')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    store_name = models.CharField(max_length=100, default='ヨドバシ')
    url = models.URLField()
    image_url = models.URLField(blank=True)
    point = models.IntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.component.name} - {self.store_name}'
