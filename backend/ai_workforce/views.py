from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
# NEW: Import Permissions and Authentication classes
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework.generics import CreateAPIView # CreateAPIView for signup
from rest_framework_simplejwt.authentication import JWTAuthentication 
# Note: You only need to import JWTAuthentication here if you DON'T set it as the default 
# in settings.py, but doing so globally is better. We'll rely on settings.py for now.

from .models import Project, Agent, Task, Job, Artifact, Audit
from .serializers import *
from .core.manager_agent import manager_handle_new_instruction


# --- NEW: RegisterView for Signup ---
class RegisterView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny] # Allow unauthenticated users to create accounts
# ------------------------------------

class ProjectViewSet(viewsets.ModelViewSet):
    # --- NEW: Security Settings ---
    # Requires a valid JWT token
    permission_classes = [IsAuthenticated] 
    
    # NEW: Override the default queryset to ONLY return projects belonging to the logged-in user
    def get_queryset(self):
        # request.user is available because of JWTAuthentication
        return Project.objects.filter(user=self.request.user).order_by('-created_at')
    # -----------------------------
    
    queryset = Project.objects.all() 
    serializer_class = ProjectSerializer

    # NEW: Automatically assign the currently logged-in user as the project owner upon creation
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def instruct(self, request, pk=None):
        """CEO gives instruction to Manager"""
        project = self.get_object()
        
        # Security check: Ensure the user owns the project before instructing
        if project.user != request.user:
            return Response({'error': 'Not authorized to instruct this project.'}, status=status.HTTP_403_FORBIDDEN)
            
        instruction = request.data.get('instruction')
        
        if not instruction:
            return Response({'error': 'Instruction required'}, status=status.HTTP_400_BAD_REQUEST)
            
        # Trigger Manager Logic asynchronously (consider moving this to a Celery task later if it blocks too long)
        manager_handle_new_instruction(project.id, instruction)
        
        return Response({'status': 'Instruction received, Manager is processing'}, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=['get'])
    def team(self, request, pk=None):
        """Get all agents for this project"""
        project = self.get_object()
        # The get_object() already ensures ownership via permission checks/queryset filtering
        agents = Agent.objects.filter(project=project)
        serializer = AgentSerializer(agents, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def artifacts(self, request, pk=None):
        """Get all artifacts for this project"""
        project = self.get_object()
        # The get_object() already ensures ownership via permission checks/queryset filtering
        artifacts = Artifact.objects.filter(project=project).order_by('created_at')
        serializer = ArtifactSerializer(artifacts, many=True)
        return Response(serializer.data)

class AgentViewSet(viewsets.ReadOnlyModelViewSet):
    # Agents are related to projects, so we'll secure the views that retrieve them
    permission_classes = [IsAuthenticated]
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer

class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

class JobViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Job.objects.all()
    serializer_class = JobSerializer

class ArtifactViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Artifact.objects.all()
    serializer_class = ArtifactSerializer

class AuditViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Audit.objects.all()
    serializer_class = AuditSerializer

