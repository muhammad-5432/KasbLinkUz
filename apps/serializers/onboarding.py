from rest_framework.exceptions import ValidationError
from rest_framework.fields import CharField, ImageField, IntegerField
from rest_framework.relations import PrimaryKeyRelatedField
from rest_framework.serializers import ModelSerializer, Serializer

from apps.models import District, Region, Service, User, Worker, WorkerService


class RoleSerializer(Serializer):
    role = CharField()

    def validate_role(self, value):
        if value not in (User.Role.WORKER, User.Role.CUSTOMER):
            raise ValidationError("Faqat 'worker' yoki 'customer' bo'lishi mumkin.")
        return value


class CustomerOnboardingSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'region', 'district')
        extra_kwargs = {
            'region': {'queryset': Region.objects.all()},
            'district': {'queryset': District.objects.all()},
        }

    def validate(self, attrs):
        district = attrs.get('district')
        region = attrs.get('region')
        if district and region and district.region_id != region.id:
            raise ValidationError({'district': "Bu tuman tanlangan viloyatga tegishli emas."})
        return attrs

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.is_onboarded = True
        instance.save()
        return instance


class WorkerServiceInputSerializer(Serializer):
    service = IntegerField()
    price = IntegerField(min_value=0)


class WorkerOnboardingSerializer(Serializer):
    first_name = CharField(max_length=50)
    last_name = CharField(max_length=50)
    region = PrimaryKeyRelatedField(queryset=Region.objects.all())
    district = PrimaryKeyRelatedField(queryset=District.objects.all())
    experience_years = CharField(max_length=10)
    bio = CharField(max_length=750, required=False, allow_blank=True)
    profile_image = ImageField(required=False)
    services = WorkerServiceInputSerializer(many=True)

    def validate_experience_years(self, value):
        valid = [c[0] for c in Worker.ExperienceYears.choices]
        if value not in valid:
            raise ValidationError(f"Mumkin qiymatlar: {valid}")
        return value

    def validate_services(self, value):
        if not value:
            raise ValidationError("Kamida 1 ta xizmat kiritilishi shart.")
        ids = [s['service'] for s in value]
        if len(ids) != len(set(ids)):
            raise ValidationError("Bir xizmatni ikki marta kiritib bo'lmaydi.")
        if Service.objects.filter(id__in=ids).count() != len(ids):
            raise ValidationError("Bir yoki bir nechta xizmat mavjud emas.")
        return value

    def validate(self, attrs):
        region = attrs.get('region')
        district = attrs.get('district')
        if district.region_id != region.id:
            raise ValidationError({'district': "Bu tuman ushbu viloyatga tegishli emas."})
        return attrs

    def save(self, user):
        user.first_name = self.validated_data['first_name']
        user.last_name = self.validated_data['last_name']
        user.region = self.validated_data['region']
        user.district = self.validated_data['district']
        if 'profile_image' in self.validated_data:
            user.profile_image = self.validated_data['profile_image']
        user.is_onboarded = True
        user.save()

        worker, _ = Worker.objects.get_or_create(user=user)
        worker.experience_years = self.validated_data['experience_years']
        worker.bio = self.validated_data.get('bio', '')
        worker.save()

        service_ids = [s['service'] for s in self.validated_data['services']]
        service_map = {s.id: s for s in Service.objects.filter(id__in=service_ids)}
        WorkerService.objects.bulk_create([
            WorkerService(
                worker=worker,
                service=service_map[s['service']],
                price=s['price']
            )
            for s in self.validated_data['services']
        ], ignore_conflicts=True)

        return worker
