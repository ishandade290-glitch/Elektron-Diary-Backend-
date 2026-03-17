from .models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import verify_email_code
from .services import send_verification_code
from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Subject, Lesson, Homework, Remind
from .serializers import (
    SubjectSerializer,
    LessonSerializer,
    HomeworkSerializer,
    RemindSerializer,
    RegisterSerializer,
    VerifyEmailSerializer
)


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated]


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Lesson.objects.filter(users=self.request.user)


class HomeworkViewSet(viewsets.ModelViewSet):
    queryset = Homework.objects.all()
    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Homework.objects.filter(lesson__users=self.request.user)


class RemindViewSet(viewsets.ModelViewSet):
    queryset = Remind.objects.all()
    serializer_class = RemindSerializer
    permission_classes = [IsAuthenticated]

class VerifyEmailView(APIView):
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "Пользователь не найден"}, status=400)

        success = verify_email_code(user, code)
        if not success:
            return Response({"detail": "Неверный или просроченный код"}, status=400)

        return Response({"detail": "Email подтвержден"})

User = get_user_model()

class RegisterView(APIView):
    def post(self, request):
        print(request.data)
        username = request.data.get("username")
        email = request.data.get("email")
        password = request.data.get("password")

        if not username or not email or not password:
            return Response({"detail": "Все поля обязательны"}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_active=True          
        )

        send_verification_code(user)

        return Response({"detail": "Пользователь создан, код отправлен на email"}, status=status.HTTP_201_CREATED)
    







