from ai_workforce.models import Job
# Import strictly inside function to avoid circular imports if needed
# from ai_workforce.core.agent_runtime import execute_job 

def create_job_for_task(task, agent, input_payload):
    """Creates a Job record and enqueues it to Celery"""
    from ai_workforce.tasks import execute_job_task # Import the Celery task

    job = Job.objects.create(
        agent=agent,
        task=task,
        input_payload=input_payload,
        status='queued'
    )
    
    # Enqueue to Redis via Celery
    execute_job_task.delay(job.id)
    return job