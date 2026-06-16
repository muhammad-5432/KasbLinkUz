from rest_framework.fields import CharField, SerializerMethodField
from rest_framework.serializers import ModelSerializer

from apps.models import (
    District, Job, JobPost, Region, SavedWorker,
    Section, Service, User, Worker, WorkerService,
)
from apps.serializers.profiles import DistrictSerializer, RegionSerializer


# ── Lookup serializers ────────────────────────────────────────────

class SectionSerializer(ModelSerializer):
    class Meta:
        model = Section
        fields = ('id', 'name')


class JobSerializer(ModelSerializer):
    class Meta:
        model = Job
        fields = ('id', 'name')


class ServiceSerializer(ModelSerializer):
    class Meta:
        model = Service
        fields = ('id', 'name')


# ── Worker card (list) ────────────────────────────────────────────

class WorkerServiceCardSerializer(ModelSerializer):
    service_name = CharField(source='service.name', read_only=True)

    class Meta:
        model = WorkerService
        fields = ('service_name', 'price')


class WorkerCardSerializer(ModelSerializer):
    full_name = SerializerMethodField()
    region = RegionSerializer(source='user.region', read_only=True)
    district = DistrictSerializer(source='user.district', read_only=True)
    profile_image = SerializerMethodField()
    avg_rating = SerializerMethodField()
    services = WorkerServiceCardSerializer(source='worker_services', many=True, read_only=True)
    phone = SerializerMethodField()

    class Meta:
        model = Worker
        fields = (
            'id', 'full_name', 'region', 'district', 'profile_image',
            'avg_rating', 'review_count', 'services', 'phone',
        )

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip()

    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.user.profile_image and request:
            return request.build_absolute_uri(obj.user.profile_image.url)
        return None

    def get_avg_rating(self, obj):
        if obj.review_count >= 5:
            return str(obj.avg_rating)
        return None

    def get_phone(self, obj):
        if obj.is_available:
            return obj.user.phone
        return None


# ── Saved workers ─────────────────────────────────────────────────

class SavedWorkerSerializer(ModelSerializer):
    worker_detail = WorkerCardSerializer(source='worker', read_only=True)

    class Meta:
        model = SavedWorker
        fields = ('id', 'worker', 'worker_detail', 'created_at')
        extra_kwargs = {'worker': {'write_only': True}}


# ── Job posts ─────────────────────────────────────────────────────

class JobPostListSerializer(ModelSerializer):
    section_name = CharField(source='section.name', read_only=True)
    job_name = CharField(source='job.name', read_only=True)
    region_name = CharField(source='region.name', read_only=True)
    district_name = CharField(source='district.name', read_only=True)

    class Meta:
        model = JobPost
        fields = (
            'id', 'title', 'description',
            'section', 'section_name',
            'job', 'job_name',
            'region', 'region_name',
            'district', 'district_name',
            'created_at', 'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at')


class JobPostDetailSerializer(ModelSerializer):
    """Detail view — user.phone ko'rsatiladi (faqat workerlar uchun)."""
    section_name = CharField(source='section.name', read_only=True)
    job_name = CharField(source='job.name', read_only=True)
    region_name = CharField(source='region.name', read_only=True)
    district_name = CharField(source='district.name', read_only=True)
    user_phone = CharField(source='user.phone', read_only=True)
    user_full_name = SerializerMethodField()

    class Meta:
        model = JobPost
        fields = (
            'id', 'title', 'description',
            'section', 'section_name',
            'job', 'job_name',
            'region', 'region_name',
            'district', 'district_name',
            'user_full_name', 'user_phone',
            'created_at', 'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at')

    def get_user_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip()


class JobPostCreateSerializer(ModelSerializer):
    class Meta:
        model = JobPost
        fields = ('title', 'description', 'section', 'job', 'region', 'district')
