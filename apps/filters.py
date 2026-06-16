from django_filters import FilterSet, NumberFilter

from apps.models import JobPost, Worker


class WorkerFilter(FilterSet):
    section = NumberFilter(field_name='worker_services__service__job__section', distinct=True)
    job = NumberFilter(field_name='worker_services__service__job', distinct=True)
    region = NumberFilter(field_name='user__region')
    district = NumberFilter(field_name='user__district')
    min_price = NumberFilter(field_name='worker_services__price', lookup_expr='gte', distinct=True)
    max_price = NumberFilter(field_name='worker_services__price', lookup_expr='lte', distinct=True)

    class Meta:
        model = Worker
        fields = ('section', 'job', 'region', 'district', 'min_price', 'max_price')


class JobPostFilter(FilterSet):
    class Meta:
        model = JobPost
        fields = ('section', 'job', 'region', 'district')
