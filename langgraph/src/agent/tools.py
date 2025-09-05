
from typing import Any, Callable, List, Optional, cast


from langgraph.runtime import get_runtime
from agent.context import Context


async def validate_id(id_number) -> bool:
    # runtime = get_runtime(Context)
    return len(id_number) == 10 

async def validate_address(address) -> bool:
    return "Street" in address 

async def sanctions_lookup(name) -> str:
    sanctions_list = ["John Doe", "Maria Ivanova"]
    return name in sanctions_list


TOOLS: List[Callable[..., Any]] = [validate_address, validate_id, sanctions_lookup]
