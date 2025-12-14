from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Project, Agent, Task, Job, Artifact, Audit, AgentMemory


User = get_user_model()

# --- NEW: RegisterSerializer for Signup ---
class RegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2']
        extra_kwargs = {'password': {'write_only': True, 'style': {'input_type': 'password'}}}

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user

class ProjectSerializer(serializers.ModelSerializer):
    # NEW: Read-only field to show the username of the project owner
    owner_username = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = Project
        # NEW: Ensure 'user' is included in fields
        fields = ['id', 'user', 'owner_username', 'name', 'description', 'created_at'] 
        # Make 'user' read-only for safety; it will be set by the view's perform_create
        read_only_fields = ['user'] 

class AgentSerializer(serializers.ModelSerializer):
    memory_size = serializers.SerializerMethodField()
    class Meta:
        model = Agent
        fields = '__all__'
    
    def get_memory_size(self, obj):
        # Handle case where AgentMemory might not exist yet
        try:
            return len(obj.memory.messages)
        except AgentMemory.DoesNotExist:
            return 0

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'

class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = '__all__'

class ArtifactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artifact
        fields = '__all__'

class AuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Audit
        fields = '__all__'