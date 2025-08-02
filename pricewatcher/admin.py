# authapp/admin.py
from django.contrib import admin
from .models import Component, Price, PCBuild, UserProfile

admin.site.register(Component)
admin.site.register(Price)
admin.site.register(PCBuild)
admin.site.register(UserProfile)
