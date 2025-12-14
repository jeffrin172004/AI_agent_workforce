from pydantic import BaseModel, Field
import json
from django.db import transaction
from django.utils import timezone
from ai_workforce.models import Project, Agent, Task, Audit, AgentMemory
from .llm_client import call_llm
from .task_router import create_job_for_task
from typing import List,Dict

# --- Pydantic Schema for Manager Output (CRITICAL for Autonomy) ---
class AgentRole(BaseModel):
    """Defines a required worker agent role."""
    role_name: str = Field(description="The professional role needed (e.g., 'Frontend Developer', 'Data Engineer').")
    system_prompt_basis: str = Field(description="A brief description of this agent's core task and expertise.")

class TaskPlan(BaseModel):
    """Defines a discrete task to be assigned to a worker agent."""
    title: str = Field(description="A concise title for the task (e.g., 'Setup Django ORM').")
    description: str = Field(description="Detailed, actionable instructions for the worker agent to execute.")
    assigned_role: str = Field(description="The required AgentRole name for this task (must match a role_name in required_agents).")

class ManagerPlan(BaseModel):
    """The overall structured output for the Manager Agent's planning."""
    required_agents: List[AgentRole] = Field(description="A list of required roles for the project.")
    tasks: List[TaskPlan] = Field(description="A list of specific, sequential tasks derived from the user's instruction.")

# --- Manager Agent Logic ---

def get_manager_prompt(user_instruction: str, existing_agents: List[str], schema_instructions: str) -> List[Dict[str, str]]:
    """Constructs the Manager's prompt to guide it to output the required JSON plan."""
    
    current_team = ", ".join(existing_agents) if existing_agents else "None"

    system_prompt = f"""
    You are the Autonomous Project Manager (APM). Your job is to analyze the CEO's instruction and break it down into an actionable, structured plan.
    1. Determine the necessary worker roles (e.g., Backend Developer, UI Designer).
    2. Create a detailed list of tasks derived from the instruction.
    3. You MUST assign each task to one of the required roles.

    Current Agents on the team: {current_team}
    
    You MUST output a single JSON object that conforms to the provided schema. {schema_instructions}
    """
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"CEO Instruction: {user_instruction}"}
    ]

@transaction.atomic
def manager_handle_new_instruction(project_id: int, user_instruction: str):
    """
    Handles a new instruction from the CEO, uses LLM to generate a plan,
    hires agents, and assigns tasks.
    """
    project = Project.objects.select_for_update().get(id=project_id)
    manager = Agent.objects.get(project=project, is_manager=True)
    
    # 1. Prepare Prompt and Schema
    schema_instructions = f"JSON SCHEMA: {ManagerPlan.model_json_schema()}"
    messages = get_manager_prompt(user_instruction, list(project.agents.values_list('name', flat=True)), schema_instructions)

    Audit.objects.create(project=project, actor=manager.name, action="Analyze Instruction (LLM)", details=f"Instruction: {user_instruction[:100]}...")

    try:
        # 2. Call LLM for Structured Plan
        # We tell the LLM client we expect JSON
        raw_plan_json, usage = call_llm(manager.model_name, messages, json_mode=True)
        
        # 3. Parse and Validate the Structured Plan using Pydantic
        # This will raise a ValidationError if the JSON is malformed or invalid
        manager_plan = ManagerPlan.model_validate_json(raw_plan_json)

    except Exception as e:
        # Record failure if LLM call fails or JSON parsing fails
        error_msg = f"Manager failed to generate plan or parse JSON: {e}"
        Audit.objects.create(project=project, actor=manager.name, action="Planning Failed", details=error_msg)
        return

    # 4. Autonomous Hiring (Based on Plan)
    existing_roles = set(project.agents.values_list('role', flat=True))
    for required_agent in manager_plan.required_agents:
        if required_agent.role_name not in existing_roles:
            # Hire new worker agent
            new_agent = Agent.objects.create(
                project=project,
                name=f"Worker ({required_agent.role_name})",
                role=required_agent.role_name,
                system_prompt=required_agent.system_prompt_basis,
                is_manager=False,
                model_name='gpt-4o-mini' # Default model for workers
            )
            AgentMemory.objects.create(agent=new_agent)
            Audit.objects.create(project=project, actor=manager.name, action="Hired Agent", details=f"Hired {new_agent.name}")

    # 5. Task Assignment and Job Dispatch
    available_workers = {a.role: a for a in Agent.objects.filter(project=project, is_manager=False)}
    
    for plan_task in manager_plan.tasks:
        worker = available_workers.get(plan_task.assigned_role)
        if not worker:
            Audit.objects.create(project=project, actor=manager.name, action="Assignment Failed", details=f"No worker found for role: {plan_task.assigned_role}. Task ignored.")
            continue

        # Create Task
        new_task = Task.objects.create(
            project=project,
            title=plan_task.title,
            description=plan_task.description,
            status='pending',
            assigned_agent=worker
        )
        
        # Dispatch Job to Celery Worker
        input_payload = {"instruction": plan_task.description}
        create_job_for_task(new_task, worker, input_payload)
        
        Audit.objects.create(project=project, actor=manager.name, action="Task Assigned", details=f"Assigned Task '{new_task.title}' to {worker.name}")

    # Final Audit Log
    Audit.objects.create(project=project, actor=manager.name, action="Planning Complete", details="All tasks generated and dispatched.")