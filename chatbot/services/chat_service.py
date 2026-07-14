import json

import requests
from groq import RateLimitError

from services.config import get_sim_service_url
from services.context_retrieval import retrieve_context
from services.llm_client import groq_client
from services.prompt_config import SYSTEM_PROMPTS


def get_sim_credentials_tool(phone_number: str) -> str:
    """Call the SIM service and return the credentials as a JSON string."""
    try:
        sim_service_url = get_sim_service_url()
        resp = requests.get(f"{sim_service_url}/sim/{phone_number}/credentials", timeout=10)
        resp.raise_for_status()
        return json.dumps(resp.json())
    except Exception as e:
        # Catch any exceptions (e.g., network issues, invalid responses) and return an error message
        return json.dumps({"error": str(e)})


def get_tools():
    """Defines the tools available to the assistant."""
    return [
        {
            "type": "function",
            "function": {
                "name": "get_sim_credentials",
                "description": "Get SIM PIN, PUK, status, and Owner for a \
                            given phone number",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "phone_number": {
                            "type": "string",
                            "description": "Phone number digits only",
                        }
                    },
                    "required": ["phone_number"],
                },
            },
        }
    ]


def __get_system_prompt(type: str) -> str:
    """Returns the system prompt based on the type."""
    return SYSTEM_PROMPTS.get(type)


def trim_history(history: list[dict], max_history: int = 2) -> list[dict]:
    """Trim the conversation history to the last N messages."""
    return history[-max_history:] if history else []


def build_prompt(question: str, history: list[dict], instructions: str) -> list[dict]:
    """
    Builds the prompt to be sent to the assistant,
    including the system instructions, conversation history, and context.
    """

    # build context
    context = build_context(question)

    # user prompt
    user_prompt = (
        f"Question: {question}\n\nContext:\n{context}" if context else f"Question: {question}"
    )

    # Trim conversation history to avoid exceeding token limits
    history = trim_history(history)

    # build prompt
    prompt = [
        {"role": "system", "content": instructions},
        *history,
        {"role": "user", "content": user_prompt},
    ]

    return prompt


def build_context(question: str) -> str:
    """
    Retrieves relevant context chunks for the given question
    and formats them into a string to be included in the prompt.
    """
    matches = retrieve_context(question)

    if not matches:
        return ""
    
    context = []
    seen = set()
    
    # Build context from the retrieved matches, ensuring no duplicates
    for chunk in matches:
        key = (chunk.get("article_id"), chunk.get("chunk_id"))
        if key in seen:
            continue
        seen.add(key)

        context.append(f"Category: {chunk.get('sub_category')}")
        context.append(f"TITLE: {chunk.get('title')}")
        context.append(f"CHUNK: {chunk.get('content')}")
        context.append("")
        
    return "\n".join(context).strip()


def build_tool_calls_message(tool_calls: list) -> list[dict]:
    """Builds messages for tool calls and appends them to the message history."""

    history = []

    # Map tool name -> local function
    available_functions = {"get_sim_credentials": get_sim_credentials_tool}

    # Execute each tool call and add the results to the message history
    for tool_call in tool_calls:
        func_name = tool_call.function.name  # Name of the function to call
        func_args = json.loads(tool_call.function.arguments)  # Arguments
        result_content = available_functions[func_name](**func_args)

        # Build message for each tool call and append to history
        history.append(
            {
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": func_name,
                "content": result_content,
            }
        )

    return history


def create_chat_completion(llm_kwargs: dict) -> str:
    """Creates a chat completion with the given arguments."""
    return groq_client.chat.completions.create(**llm_kwargs)


def call_llm(
    question: str,
    history: list[dict] = None,
    model: str = "openai/gpt-oss-120b",
    type: str = "support_assistant",
) -> str:
    """
    Orchestrates the LLM call, including building the prompt,
    handling tool calls, and returning the final response.
    """

    # Get system prompt for the Support assistant
    system_prompt = __get_system_prompt(type)

    # Set temperature for deterministic responses
    temperature = 0.0

    # Build message
    message_history = build_prompt(question, history, system_prompt)

    # Define arguments for the LLM call
    llm_kwargs = {
        "model": model,
        "messages": message_history,
        "tools": get_tools(),
        "tool_choice": "auto",
        "temperature": temperature,
    }

    # Call the LLM
    response = create_chat_completion(llm_kwargs)

    # Get the response message and any tool calls
    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # Check for tool calls and handle them
    if tool_calls:
        # Get tool call messages
        tool_call_messages = build_tool_calls_message(tool_calls)

        # Add tool call messages to history
        message_history.extend(tool_call_messages)

        # Arguments to call the llm
        llm_kwargs = {"model": model, "messages": message_history, "temperature": temperature}

        response = create_chat_completion(llm_kwargs)
        return response.choices[0].message.content

    return response_message.content


def invoke_assistant(question: str, history: list[dict]) -> str:
    """
    Invokes the assistant with the given question
    and conversation history.
    """

    try:
        # Call the LLM and return the response
        response = call_llm(question, history)
        return response
    # Handle exceptions
    except RateLimitError:  # rate limit exceeded
        return "De momento não estou disponível. Pode tentar novamente dentro de alguns instantes."
    except Exception:  # other errors
        return "Ocorreu um erro inesperado. Por favor tente novamente mais tarde."
