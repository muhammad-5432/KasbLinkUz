from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.models import User
from apps.serializers.auth import PhoneSerializer
from apps.serializers.onboarding import (
    CustomerOnboardingSerializer,
    RoleSerializer,
    WorkerOnboardingSerializer,
)


@extend_schema(tags=['Onboarding'])
class RoleSelectView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = RoleSerializer

    @extend_schema(request=RoleSerializer)
    def post(self, request: Request) -> Response:
        user: User = request.user
        if user.role is not None or user.is_onboarded:
            return Response({'detail': "Rol allaqachon belgilangan."}, status=400)
        serializer = RoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.role = serializer.validated_data['role']
        user.save(update_fields=['role'])
        return Response({'role': user.role})


@extend_schema(tags=['Onboarding'])
class PhoneSaveView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = PhoneSerializer

    @extend_schema(request=PhoneSerializer)
    def post(self, request: Request) -> Response:
        serializer = PhoneSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.phone = serializer.validated_data['phone']
        request.user.save(update_fields=['phone'])
        return Response({'detail': "Telefon saqlandi."})


@extend_schema(tags=['Onboarding'])
class CustomerOnboardingView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CustomerOnboardingSerializer

    @extend_schema(request=CustomerOnboardingSerializer)
    def post(self, request: Request) -> Response:
        user: User = request.user
        if user.role != is_customer:
            return Response({'detail': "Faqat customer uchun."}, status=403)
        serializer = CustomerOnboardingSerializer(instance=user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': "Profil to'ldirildi."})


@extend_schema(tags=['Onboarding'])
class WorkerOnboardingView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = WorkerOnboardingSerializer

    @extend_schema(request=WorkerOnboardingSerializer)
    def post(self, request: Request) -> Response:
        user: User = request.user
        if user.role != User.Role.WORKER:
            return Response({'detail': "Faqat worker uchun."}, status=403)
        serializer = WorkerOnboardingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=user)
        return Response({'detail': "Profil to'ldirildi."}, status=201)


@extend_schema(tags=['Onboarding'])
class OnboardingStatusView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request: Request) -> Response:
        user: User = request.user
        if user.is_onboarded:
            return Response({'step': 'done'})
        if user.role == User.Role.CUSTOMER and user.first_name:
            return Response({'step': 'done'})
            
        if not user.phone:
            return Response({'step': 'phone'})
            
        if not user.role:
            return Response({'step': 'role_select'})
            
        if user.role == User.Role.CUSTOMER:
            return Response({'step': 'customer_info'})
            
        if user.role == User.Role.WORKER:
            return Response({'step': 'worker_info'})
            
        return Response({'step': 'done'})