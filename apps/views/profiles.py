from django.db.models import Avg
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import RetrieveAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.models import JobPost, PortfolioMedia, Review, User, Worker, WorkerService
from apps.serializers.profiles import (
    ClientPublicSerializer,
    PortfolioMediaSerializer,
    ReviewCreateSerializer,
    ReviewSerializer,
    WorkerOwnSerializer,
    WorkerPublicSerializer,
    WorkerServicePublicSerializer,
    WorkerUpdateSerializer,
    WorkerUserUpdateSerializer,
)


@extend_schema(tags=['Worker Profiles'])
class WorkerPublicProfileView(RetrieveAPIView):
    serializer_class = WorkerPublicSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)
    queryset = Worker.objects.select_related(
        'user', 'user__region', 'user__district'
    ).prefetch_related(
        'worker_services__service__job__section',
        'portfolio_media',
        'reviews',
    )

    def get_serializer_context(self):
        return {'request': self.request}


@extend_schema(tags=['Worker Profiles'])
class WorkerOwnProfileView(APIView):
    permission_classes = (IsAuthenticated,)
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = WorkerOwnSerializer

    def get_worker(self, user):
        try:
            return Worker.objects.select_related(
                'user', 'user__region', 'user__district'
            ).prefetch_related(
                'worker_services__service__job__section',
                'portfolio_media',
                'reviews',
            ).get(user=user)
        except Worker.DoesNotExist:
            raise PermissionDenied("Worker profili topilmadi.")

    def get(self, request: Request) -> Response:
        worker = self.get_worker(request.user)
        serializer = WorkerOwnSerializer(worker, context={'request': request})
        return Response(serializer.data)

    @extend_schema(request=WorkerUpdateSerializer)
    def patch(self, request: Request) -> Response:
        worker = self.get_worker(request.user)

        worker_serializer = WorkerUpdateSerializer(
            worker, data=request.data, partial=True
        )
        worker_serializer.is_valid(raise_exception=True)
        worker_serializer.save()

        user_serializer = WorkerUserUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        user_serializer.is_valid(raise_exception=True)
        user_serializer.save()

        return Response(WorkerOwnSerializer(
            self.get_worker(request.user),
            context={'request': request}
        ).data)


@extend_schema(tags=['Worker Services'])
class WorkerServicesView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = WorkerServicePublicSerializer

    def post(self, request: Request) -> Response:
        worker = request.user.worker
        service_id = request.data.get('service')
        price = request.data.get('price')
        if not service_id or price is None:
            raise ValidationError("service va price majburiy.")
        ws, created = WorkerService.objects.get_or_create(
            worker=worker,
            service_id=service_id,
            defaults={'price': price}
        )
        if not created:
            ws.price = price
            ws.save(update_fields=['price'])
        return Response(WorkerServicePublicSerializer(ws).data, status=201 if created else 200)

    def delete(self, request: Request, pk: int) -> Response:
        WorkerService.objects.filter(worker=request.user.worker, pk=pk).delete()
        return Response(status=204)


@extend_schema(tags=['Worker Portfolio'])
class PortfolioView(APIView):
    permission_classes = (IsAuthenticated,)
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = PortfolioMediaSerializer

    def post(self, request: Request) -> Response:
        worker = request.user.worker
        if worker.portfolio_media.count() >= 15:
            raise ValidationError("Maksimal 15 ta rasm bo'lishi mumkin.")
        file = request.FILES.get('file')
        if not file:
            raise ValidationError("Fayl yuborilmadi.")
        media = PortfolioMedia.objects.create(worker=worker, file_url=file)
        return Response(PortfolioMediaSerializer(media).data, status=201)

    def delete(self, request: Request, pk: int) -> Response:
        PortfolioMedia.objects.filter(worker=request.user.worker, pk=pk).delete()
        return Response(status=204)


@extend_schema(tags=['Worker Reviews'])
class ReviewListCreateView(APIView):
    permission_classes = (IsAuthenticatedOrReadOnly,)
    serializer_class = ReviewCreateSerializer

    def get(self, request: Request, pk: int) -> Response:
        reviews = Review.objects.filter(worker_id=pk).select_related('user')
        return Response(ReviewSerializer(reviews, many=True).data)

    def post(self, request: Request, pk: int) -> Response:
        user: User = request.user
        try:
            worker = Worker.objects.get(pk=pk)
        except Worker.DoesNotExist:
            raise ValidationError("Usta topilmadi.")

        if hasattr(user, 'worker') and user.worker.pk == pk:
            raise PermissionDenied("O'zingizga sharh qoldira olmaysiz.")

        if Review.objects.filter(user=user, worker_id=pk).exists():
            raise ValidationError("Siz bu ustaga allaqachon sharh qoldirgansiz.")

        serializer = ReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(user=user, worker=worker)

        agg = Review.objects.filter(worker=worker).aggregate(avg=Avg('rating'))
        worker.avg_rating = agg['avg'] or 0
        worker.review_count = Review.objects.filter(worker=worker).count()
        worker.save(update_fields=['avg_rating', 'review_count'])

        return Response(ReviewSerializer(review).data, status=201)


@extend_schema(tags=['Client Profiles'])
class ClientPublicProfileView(RetrieveAPIView):
    serializer_class = ClientPublicSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        user: User = self.request.user
        if not hasattr(user, 'worker'):
            raise PermissionDenied("Faqat worker ko'ra oladi.")
        job_post_id = self.request.query_params.get('job_post_id')
        if not job_post_id:
            raise ValidationError("job_post_id majburiy.")
        try:
            job_post = JobPost.objects.select_related('user').get(pk=job_post_id)
        except JobPost.DoesNotExist:
            raise ValidationError("Ish e'loni topilmadi.")
        return job_post.user