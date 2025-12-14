from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Project, Agent, AgentMemory, Audit

@receiver(post_save, sender=Project)
def create_manager_agent(sender, instance, created, **kwargs):
    """Automatically create a Manager Agent when a Project is created"""
    if created:
        print(f" Creating Manager Agent for Project: {instance.name}")
        
        manager = Agent.objects.create(
            project=instance,
            name="Manager (AI)",
            role="Project Manager",
            model_name="gpt-4o-mini",
            system_prompt="You are the Manager. You hire workers and assign tasks.",
            is_manager=True,
            status="active"
        )
        
        # Create Memory
        AgentMemory.objects.create(agent=manager)
        
        # Log Audit
        Audit.objects.create(
            project=instance,
            actor="System",
            action="Project Initialization",
            details="Created Project and spawned Manager Agent"
        )