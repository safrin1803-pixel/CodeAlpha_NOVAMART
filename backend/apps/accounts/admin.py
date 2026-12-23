from django.contrib import admin
from .models import CustomerProfile, Address, Notification, PasswordResetToken, NewsletterSubscriber

admin.site.register(CustomerProfile)
admin.site.register(Address)
admin.site.register(Notification)
admin.site.register(PasswordResetToken)
admin.site.register(NewsletterSubscriber)
