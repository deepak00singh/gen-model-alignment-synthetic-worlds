from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Use email as the primary identifier
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    
    # Custom Profile Fields
    phone = models.CharField(max_length=20, null=True, blank=True)
    company = models.CharField(max_length=255, null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    tier = models.CharField(max_length=50, default='free') # free, pro, enterprise
    is_admin = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def save(self, *args, **kwargs):
        # Set username to email if not provided
        if not self.username:
            self.username = self.email
        # Avoid "multiple values for keyword argument 'using'"
        kwargs.pop('using', None)
        # Mirroring: Save to both DBs
        super(User, self).save(using='default', *args, **kwargs)
        super(User, self).save(using='backup', *args, **kwargs)

class PredictionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='predictions', null=True)
    input_data = models.JSONField()
    prediction = models.FloatField(null=True)
    confidence = models.FloatField(null=True)
    timestamp = models.DateTimeField(default=timezone.now)
    world = models.CharField(max_length=100, null=True)
    scenario = models.CharField(max_length=100, null=True)
    physics_accuracy = models.IntegerField(default=0)
    safety_score = models.IntegerField(default=0)
    reasoning = models.TextField(null=True)

    class Meta:
        verbose_name_plural = "Prediction Histories"

    def save(self, *args, **kwargs):
        super(PredictionHistory, self).save(using='default', *args, **kwargs)
        super(PredictionHistory, self).save(using='backup', *args, **kwargs)

    def __str__(self):
        return f"Prediction for {self.user} - {self.timestamp}"

class DataItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='data_items', null=True)
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=100)
    owner = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super(DataItem, self).save(using='default', *args, **kwargs)
        super(DataItem, self).save(using='backup', *args, **kwargs)

    def __str__(self):
        return self.name

