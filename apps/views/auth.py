from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.models import User
from apps.serializers.auth import LoginSerializer, RegisterModelSerializer


def _tokens(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'role': user.role,
        'is_onboarded': user.is_onboarded,
    }


from drf_spectacular.utils import extend_schema

@extend_schema(tags=['Auth'])
class RegisterView(APIView):
    permission_classes = (AllowAny,)
    serializer_class = RegisterModelSerializer

    def post(self, request: Request) -> Response:
        serializer = RegisterModelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_tokens(user), status=201)


@extend_schema(tags=['Auth'])
class LoginView(APIView):
    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        login = serializer.validated_data['login']
        password = serializer.validated_data['password']

        if '@' in login:
            try:
                username = User.objects.get(email=login).username
            except User.DoesNotExist:
                return Response({'detail': "Foydalanuvchi topilmadi."}, status=401)
        else:
            username = login

        user = authenticate(request, username=username, password=password)
        if not user:
            return Response({'detail': "Login yoki parol noto'g'ri."}, status=401)

        return Response(_tokens(user))