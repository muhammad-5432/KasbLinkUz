from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import (
    DestroyAPIView, ListAPIView, ListCreateAPIView,
    RetrieveAPIView, RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.filters import JobPostFilter, WorkerFilter
from apps.models import (
    District, Job, JobPost, Region, SavedWorker,
    Section, Service, User, Worker,
)
from apps.pagination import StandardPagination
from apps.permissions import IsCustomer, IsWorker
from apps.serializers.feed import (
    JobPostCreateSerializer, JobPostDetailSerializer, JobPostListSerializer,
    JobSerializer, SavedWorkerSerializer, SectionSerializer,
    ServiceSerializer, WorkerCardSerializer,
)
from apps.serializers.profiles import DistrictSerializer, RegionSerializer


# ── Lookup endpoints (no auth) ───────────────────────────────────

@extend_schema(tags=['Lookup'])
class RegionListView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = RegionSerializer
    queryset = Region.objects.all()


@extend_schema(tags=['Lookup'])
class RegionDistrictsView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = DistrictSerializer

    def get_queryset(self):
        return District.objects.filter(region_id=self.kwargs['pk'])


@extend_schema(tags=['Lookup'])
class SectionListView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = SectionSerializer
    queryset = Section.objects.all()


@extend_schema(tags=['Lookup'])
class SectionJobsView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = JobSerializer

    def get_queryset(self):
        return Job.objects.filter(section_id=self.kwargs['pk'])


@extend_schema(tags=['Lookup'])
class JobServicesView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = ServiceSerializer

    def get_queryset(self):
        return Service.objects.filter(job_id=self.kwargs['pk'])


# ── Workers list ──────────────────────────────────────────────────

@extend_schema(tags=['Workers'])
class WorkerListView(ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = WorkerCardSerializer
    pagination_class = StandardPagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = WorkerFilter

    def get_queryset(self):
        return Worker.objects.filter(
            is_available=True
        ).select_related(
            'user', 'user__region', 'user__district'
        ).prefetch_related(
            'worker_services__service',
        )


# ── Saved workers ─────────────────────────────────────────────────

@extend_schema(tags=['Saved Workers'])
class SavedWorkerListCreateView(ListCreateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = SavedWorkerSerializer

    def get_queryset(self):
        return SavedWorker.objects.filter(
            user=self.request.user
        ).select_related(
            'worker__user', 'worker__user__region', 'worker__user__district',
        ).prefetch_related(
            'worker__worker_services__service',
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(tags=['Saved Workers'])
class SavedWorkerDeleteView(DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = SavedWorkerSerializer

    def get_queryset(self):
        return SavedWorker.objects.filter(user=self.request.user)


# ── Job posts ─────────────────────────────────────────────────────

@extend_schema(tags=['Job Posts'])
class JobPostListCreateView(APIView):
    """
    GET  — workers only (list all posts)
    POST — customers only (create)
    """
    serializer_class = JobPostListSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = JobPostFilter
    pagination_class = StandardPagination

    def get(self, request: Request) -> Response:
        user: User = request.user
        if not user.is_authenticated or user.role != User.Role.WORKER:
            raise PermissionDenied("Faqat workerlar ish e'lonlarini ko'ra oladi.")

        qs = JobPost.objects.select_related(
            'section', 'job', 'region', 'district', 'user'
        ).order_by('-created_at')

        # Apply filters manually
        filterset = JobPostFilter(request.query_params, queryset=qs)
        qs = filterset.qs

        # Paginate
        paginator = StandardPagination()
        page = paginator.paginate_queryset(qs, request)
        if page is not None:
            serializer = JobPostListSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)
        return Response(JobPostListSerializer(qs, many=True).data)

    @extend_schema(request=JobPostCreateSerializer, responses=JobPostListSerializer)
    def post(self, request: Request) -> Response:
        user: User = request.user
        if not user.is_authenticated or user.role != User.Role.CUSTOMER:
            raise PermissionDenied("Faqat customerlar ish e'loni joylashtira oladi.")

        serializer = JobPostCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job_post = serializer.save(user=user)
        return Response(JobPostListSerializer(job_post).data, status=201)


@extend_schema(tags=['Job Posts'])
class JobPostDetailView(APIView):
    """
    GET    — workers only (detail; user.phone visible)
    PATCH  — owner only (customer who created)
    DELETE — owner only
    """
    serializer_class = JobPostDetailSerializer

    def _get_object(self, pk):
        try:
            return JobPost.objects.select_related(
                'section', 'job', 'region', 'district', 'user'
            ).get(pk=pk)
        except JobPost.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Ish e'loni topilmadi.")

    def get(self, request: Request, pk: int) -> Response:
        user: User = request.user
        if not user.is_authenticated or user.role != User.Role.WORKER:
            raise PermissionDenied("Faqat workerlar ish e'lonini ko'ra oladi.")
        job_post = self._get_object(pk)
        return Response(JobPostDetailSerializer(job_post).data)

    @extend_schema(request=JobPostCreateSerializer, responses=JobPostDetailSerializer)
    def patch(self, request: Request, pk: int) -> Response:
        user: User = request.user
        if not user.is_authenticated:
            raise PermissionDenied("Tizimga kiring.")
        job_post = self._get_object(pk)
        if job_post.user_id != user.id:
            raise PermissionDenied("Faqat egasi tahrirlashi mumkin.")
        serializer = JobPostCreateSerializer(job_post, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(JobPostDetailSerializer(job_post).data)

    def delete(self, request: Request, pk: int) -> Response:
        user: User = request.user
        if not user.is_authenticated:
            raise PermissionDenied("Tizimga kiring.")
        job_post = self._get_object(pk)
        if job_post.user_id != user.id:
            raise PermissionDenied("Faqat egasi o'chirishi mumkin.")
        job_post.delete()
        return Response(status=204)


@extend_schema(tags=['Job Posts'])
class JobPostMyListView(ListAPIView):
    """Customer o'z e'lonlarini ko'radi."""
    permission_classes = (IsCustomer,)
    serializer_class = JobPostListSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        return JobPost.objects.filter(
            user=self.request.user
        ).select_related(
            'section', 'job', 'region', 'district'
        ).order_by('-created_at')
