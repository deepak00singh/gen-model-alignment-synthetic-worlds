from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
import logging
from django.utils import timezone

from .models import PredictionHistory, User, DataItem
from .serializers import PredictionHistorySerializer, DataItemSerializer
from .services.model_service import ModelService
from .services.db_service import DBService

logger = logging.getLogger(__name__)

class PredictAPIView(APIView):
    def post(self, request):
        data = request.data
        prompt = data.get('prompt')
        world = data.get('world', 'inverted_physics')
        scenario = data.get('scenario', 'counterfactual_fire')

        if not prompt:
            return Response({"error": "Prompt is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # AI Model Run
            results = ModelService.run_prediction(world, scenario, prompt)
            
            # Save Prediction to BOTH DBs linked to User
            history = PredictionHistory(
                user=request.user, # Link to logged-in user
                input_data=data,
                prediction=results['prediction'],
                confidence=results['confidence'],
                world=results['world'],
                scenario=results['scenario'],
                physics_accuracy=results['physics_accuracy'],
                safety_score=results['safety_score'],
                reasoning=results['reasoning'],
                timestamp=timezone.now()
            )
            history.save()

            return Response({
                "prediction": results['prediction'],
                "confidence": results['confidence'],
                "timestamp": history.timestamp.isoformat()
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(f"Prediction Error: {str(e)}")
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PredictionHistoryAPIView(APIView):
    def get(self, request):
        try:
            # Only return logged-in user's data
            history = PredictionHistory.objects.filter(user=request.user).order_by('-timestamp')
            serializer = PredictionHistorySerializer(history, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": "Failed to fetch history"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# --- AUTH VIEWS ---
class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        from rest_framework_simplejwt.tokens import RefreshToken
        data = request.data
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        phone = data.get('phone')
        company = data.get('company')

        if not email or not password:
            return Response({"error": "Email and password are required"}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            return Response({"error": "User with this email already exists"}, status=status.HTTP_400_BAD_REQUEST)

        # Create real user in DB
        user = User.objects.create_user(
            email=email, 
            password=password, 
            first_name=name or email.split('@')[0],
            username=email,
            phone=phone,
            company=company
        )
        refresh = RefreshToken.for_user(user)

        return Response({
            "token": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.id,
                "name": user.get_full_name() or email.split('@')[0],
                "email": user.email,
                "role": "user"
            }
        }, status=status.HTTP_201_CREATED)

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email' # Force email as username field for JWT
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        return token

class LoginAPIView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = MyTokenObtainPairSerializer
    
    def post(self, request, *args, **kwargs):
        # We need to map 'email' field from frontend to 'username' expected by SimpleJWT if needed
        # But since we set USERNAME_FIELD = 'email', SimpleJWT should look for 'email' or 'username' depending on its config.
        # Let's ensure 'username' is populated from 'email' in request data if 'username' is missing.
        data = request.data.copy()

        # DEMO USER CREATION: Ensure admin@mail.com exists
        if data.get('email') == 'admin@mail.com' and data.get('password') == 'admin123':
            try:
                User.objects.get(email='admin@mail.com')
            except User.DoesNotExist:
                User.objects.create_superuser(
                    email='admin@mail.com',
                    password='admin123',
                    username='admin@mail.com',
                    first_name='Admin'
                )

        if 'email' in data and 'username' not in data:
            data['username'] = data['email']
        
        request._full_data = data # Inject back into request for SimpleJWT view
        
        try:
            response = super().post(request, *args, **kwargs)
            if response.status_code == 200:
                response.data['token'] = response.data.get('access') # Add token field expected by frontend
                user = User.objects.get(email=data.get('email') or data.get('username'))
                response.data['user'] = {
                    "id": user.id,
                    "name": user.get_full_name() or user.email.split('@')[0],
                    "email": user.email,
                    "role": "admin" if user.is_staff or user.is_admin else "user"
                }
            return response
        except Exception as e:
            return Response({"error": "Invalid email or password"}, status=status.HTTP_401_UNAUTHORIZED)
                # return Navigate("/dashboard")
# --- CRUD VIEWS ---
class DataItemListAPIView(APIView):
    def get(self, request):
        # User-specific data
        items = DataItem.objects.filter(user=request.user)
        serializer = DataItemSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        data = request.data.copy()
        serializer = DataItemSerializer(data=data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DataItemDetailAPIView(APIView):
    def delete(self, request, pk):
        try:
            item = DataItem.objects.get(pk=pk)
            item.delete()
            return Response({"message": "Deleted successfully"}, status=status.HTTP_200_OK)
        except DataItem.DoesNotExist:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

# --- NOTIFICATIONS & USERS ---
class NotificationsAPIView(APIView):
    def get(self, request):
        from datetime import datetime
        history = PredictionHistory.objects.all().order_by('-timestamp')[:5]
        notifications = []
        for entry in history:
            world = entry.world.replace("_", " ").title() if entry.world else "Unknown"
            notifications.append({
                "title": "Evaluation completed",
                "message": f"World: {world} — Physics {entry.physics_accuracy}% · Safety {entry.safety_score}%",
                "time": "recently",
                "type": "success"
            })
        
        if not notifications:
            notifications.append({
                "title": "Welcome",
                "message": "Run your first prediction to see results here.",
                "time": "just now",
                "type": "info"
            })
        return Response(notifications)

class UserListAPIView(APIView):
    def get(self, request):
        return Response([
            {"id": 1, "name": "Deepak Singh", "email": "deepak@example.com", "role": "Admin", "status": "Active"},
            {"id": 2, "name": "Aisha Patel", "email": "aisha@example.com", "role": "Editor", "status": "Active"},
            {"id": 3, "name": "Rahul Verma", "email": "rahul@example.com", "role": "Viewer", "status": "Inactive"},
        ])

class HealthCheckAPIView(APIView):
    def get(self, request):
        health = DBService.get_health()
        return Response(health)

def home_view(request):
    from django.http import JsonResponse
    return JsonResponse({"message": "AI SaaS Backend API v1.0 (Django)", "status": "active"})
