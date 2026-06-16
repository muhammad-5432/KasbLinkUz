from django.db.models import Avg
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.models import User, Worker, Review


@receiver(post_save, sender=User)
def create_worker_profile(sender, instance, created, **kwargs):
    if instance.role == User.Role.WORKER:
        Worker.objects.get_or_create(user=instance)



@receiver(post_save, sender=Review)
def update_worker_rating(sender, instance, **kwargs):
    profile = instance.worker
    result = profile.reviews.aggregate(avg=Avg('rating'))
    profile.avg_rating = result['avg'] or 0
    profile.review_count = profile.reviews.count()
    profile.save(update_fields=['avg_rating', 'review_count'])
