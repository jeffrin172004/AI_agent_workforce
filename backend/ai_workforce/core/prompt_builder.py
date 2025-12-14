from typing import List, Dict, Any

def get_worker_prompt(system_prompt: str, memory_messages: List[Dict[str, str]], current_instruction: str) -> List[Dict[str, str]]:
    """
    Constructs the full conversation history for the worker agent.
    This includes the agent's identity, its memory, and the current task instruction.
    """
    # Start with the agent's identity/role definition
    messages = [
        {"role": "system", "content": system_prompt},
    ]

    # Add historical memory/context
    # In a real app, you might truncate memory_messages to fit the token window
    # messages.extend(memory_messages) 

    # Add the current instruction as the final user message
    messages.append({"role": "user", "content": current_instruction})

    return messages