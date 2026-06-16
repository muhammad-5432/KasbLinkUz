from rest_framework.fields import CharField, DecimalField, IntegerField, SerializerMethodField
from rest_framework.serializers import ModelSerializer, Serializer

from apps.models import District, PortfolioMedia, Region, Review, User, Worker, WorkerService


class RegionSerializer(ModelSerializer):
    class Meta:
        model = Region
        fields = ('id', 'name')


class DistrictSerializer(ModelSerializer):
    class Meta:
        model = District
        fields = ('id', 'name')


class PortfolioMediaSerializer(ModelSerializer):
    class Meta:
        model = PortfolioMedia
        fields = ('id', 'file_url')


class WorkerServicePublicSerializer(ModelSerializer):
    service_name = CharField(source='service.name', read_only=True)
    job_name = CharField(source='service.job.name', read_only=True)
    section_name = CharField(source='service.job.section.name', read_only=True)

    class Meta:
        model = WorkerService
        fields = ('id', 'section_name', 'job_name', 'service_name', 'price')


class ReviewSerializer(ModelSerializer):
    username = CharField(source='user.username', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'username', 'rating', 'comment', 'created_at')


class WorkerPublicSerializer(ModelSerializer):
    full_name = SerializerMethodField()
    region = RegionSerializer(source='user.region', read_only=True)
    district = DistrictSerializer(source='user.district', read_only=True)
    profile_image = SerializerMethodField()
    created_at = SerializerMethodField()
    services = WorkerServicePublicSerializer(source='worker_services', many=True, read_only=True)
    portfolio = PortfolioMediaSerializer(source='portfolio_media', many=True, read_only=True)
    avg_rating = SerializerMethodField()
    reviews = ReviewSerializer(many=True, read_only=True)
    phone = SerializerMethodField()

    class Meta:
        model = Worker
        fields = (
            'id', 'full_name', 'region', 'district', 'profile_image',
            'bio', 'experience_years', 'avg_rating', 'review_count',
            'is_available', 'created_at', 'last_online',
            'services', 'portfolio', 'reviews', 'phone',
        )

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip()

    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.user.profile_image and request:
            return request.build_absolute_uri(obj.user.profile_image.url)
        return None

    def get_created_at(self, obj):
        return obj.user.created_at.strftime('%B %Y')

    def get_avg_rating(self, obj):
        if obj.review_count >= 5:
            return str(obj.avg_rating)
        return None

    def get_phone(self, obj):
        if obj.is_available:
            return obj.user.phone
        return None


class WorkerOwnSerializer(WorkerPublicSerializer):
    """Worker o'z profilini ko'radi — phone har doim ko'rinadi."""

    class Meta(WorkerPublicSerializer.Meta):
        fields = WorkerPublicSerializer.Meta.fields

    def get_phone(self, obj):
        return obj.user.phone


class WorkerUpdateSerializer(ModelSerializer):
    class Meta:
        model = Worker
        fields = ('bio', 'experience_years', 'is_available')


class WorkerUserUpdateSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'region', 'district', 'profile_image')


class ReviewCreateSerializer(ModelSerializer):
    class Meta:
        model = Review
        fields = ('rating', 'comment')

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise ValueError("Reyting 1 dan 5 gacha bo'lishi kerak.")
        return value


class ClientPublicSerializer(ModelSerializer):
    """Faqat worker ko'radi, job post orqali."""
    region = RegionSerializer(read_only=True)
    district = DistrictSerializer(read_only=True)
    full_name = SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 'full_name', 'region', 'district',
            'phone', 'created_at', 'last_login',
        )

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()