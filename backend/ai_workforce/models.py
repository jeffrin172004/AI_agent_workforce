from django.db import models
import uuid
# Import the function to safely reference the User model
from django.contrib.auth import get_user_model

# Get the active User model (built-in or custom)
User = get_user_model()


class Project(models.Model):
    # --- NEW: Foreign Key to User ---
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='projects',
        verbose_name='Owner'
    )
    # --------------------------------
    name = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Agent(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='agents')
    name = models.CharField(max_length=100) # e.g., "Tom"
    role = models.CharField(max_length=100) # e.g., "Frontend Dev"
    model_name = models.CharField(max_length=50, default="gpt-4o-mini")
    system_prompt = models.TextField()
    is_manager = models.BooleanField(default=False)
    status = models.CharField(max_length=50, default="idle") # idle, busy
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.role})"

class AgentMemory(models.Model):
    agent = models.OneToOneField(Agent, on_delete=models.CASCADE, related_name='memory')
    # Stores list of {"role": "user/assistant", "content": "..."}
    messages = models.JSONField(default=list) 
    updated_at = models.DateTimeField(auto_now=True)

class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
    ]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    assigned_agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

class Job(models.Model):
    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='jobs')
    input_payload = models.JSONField(default=dict) # User prompt for this specific run
    output_payload = models.TextField(null=True, blank=True) # LLM Response
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='queued')
    error = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

class Artifact(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='artifacts')
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    type = models.CharField(max_length=50) # code, design, doc
    path = models.CharField(max_length=500) # File path
    content = models.TextField(null=True, blank=True) # Optional: Store content in DB too
    metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

class Audit(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='audits')
    actor = models.CharField(max_length=100) # Manager or Agent Name
    action = models.CharField(max_length=255)
    details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)