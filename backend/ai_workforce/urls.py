from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import routers
from .views import (
    ProjectViewSet, AgentViewSet, TaskViewSet, JobViewSet, 
    ArtifactViewSet, AuditViewSet, 
    RegisterView # NEW: Import RegisterView
)

router = DefaultRouter()
router.register(r'projects', ProjectViewSet)
router.register(r'agents', AgentViewSet)
router.register(r'tasks', TaskViewSet)
router.register(r'jobs', JobViewSet)
router.register(r'artifacts', ArtifactViewSet)
router.register(r'audit', AuditViewSet)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('', include(router.urls)),
]