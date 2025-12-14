from celery import shared_task
from django.utils import timezone
from ai_workforce.models import Job, AgentMemory, Artifact
from .core.llm_client import call_llm
from .core.prompt_builder import get_worker_prompt
import json

@shared_task
def execute_job_task(job_id: int):
    """
    The main Celery task that executes a Worker Agent's job via an LLM call.
    """
    job = Job.objects.select_related('task__project', 'agent').get(id=job_id)
    agent = job.agent
    task = job.task

    job.started_at = timezone.now()
    job.status = 'running'
    job.save()

    try:


        
        
        # 1. Load Memory and Build Prompt
        memory = AgentMemory.objects.get(agent=agent)

        instruction = job.input_payload['instruction']

       
        
        # Build the LLM conversation history
        messages = get_worker_prompt(agent.system_prompt, memory.messages, instruction)
        # 2. Execute LLM Call (Real API Integration)
        # Note the tuple unpacking here to capture usage data!
        response_text, usage_data = call_llm(agent.model_name, messages)

        # 3. Update Job and Artifact Records
        
        # The worker always produces an Artifact
        Artifact.objects.create(
            project=task.project,
            agent=agent,
            # *** ADD THE MISSING 'task' ARGUMENT HERE ***
            task=task, 
            type='code' if 'code' in task.title.lower() else 'report',
            content=response_text,
            path=f"{task.project.name}/{task.title}.txt"
        )

        # Append response to agent memory
        memory.messages.append({"role": "user", "content": job.input_payload['instruction']})
        memory.messages.append({"role": "assistant","content": response_text})
        memory.save()
        
        # 4. Finalize Job Status
        job.status = 'success'
        job.finished_at = timezone.now()
        
        # Save LLM usage metrics to the job record
        job.usage_tokens = usage_data['total_tokens']
        job.save()
        
        # Update Task Status
        task.status = 'completed'
        task.save()

    except Exception as e:
        # 5. Robust Error Handling: Capture failure details
        error_msg = f"Task Failed: {type(e).__name__} - {str(e)}"
        
        # The job fails, but the task might be retried later by the Manager logic
        job.status = 'failed'
        job.error = error_msg
        job.finished_at = timezone.now()
        job.save()
        
        # Re-raise the exception to allow Celery to log the full traceback
        raise e