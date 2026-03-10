import requests
from typing import Any, List, Dict
import json
from enum import Enum
import os
from rich.console import Console
from rich.markdown import Markdown

console = Console()

from tools_logic import (
    execute_command, math_operation, get_user_info,
    read_file, write_file, replace_in_file, insert_lines,
    list_directory, search_in_files, get_file_info,
    fetch_webpage, search_web, check_python_syntax,
    git_manager, fetch_webpage_dynamic, apply_patch,
    get_file_structure, execute_interactive_command
)

class Config(Enum):
    MEMORY: str = "Memory.json"
    TOOLS: str = "tools.json"

# --- Function Mapping ---
fns_map = {
    "execute_command": execute_command,
    "math_operation": math_operation,
    "get_user_info": get_user_info,
    "read_file": read_file,
    "write_file": write_file,
    "replace_in_file": replace_in_file,
    "insert_lines": insert_lines,
    "list_directory": list_directory,
    "search_in_files": search_in_files,
    "get_file_info": get_file_info,
    "fetch_webpage": fetch_webpage,
    "search_web": search_web,
    "check_python_syntax": check_python_syntax,
    "git_manager": git_manager,
    "fetch_webpage_dynamic": fetch_webpage_dynamic,
    "apply_patch": apply_patch,
    "get_file_structure": get_file_structure,
    "execute_interactive_command": execute_interactive_command
}

def LoadTools() -> List:
    if os.path.exists(Config.TOOLS.value):
        with open(Config.TOOLS.value, 'r') as f:
            return json.load(f)
    return []

def MemoryLoad() -> List:
    if os.path.exists(Config.MEMORY.value):
        try:
            with open(Config.MEMORY.value, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    return []

def SaveMemory(history: List) -> None:
    with open(Config.MEMORY.value, 'w') as f:
         json.dump(history, f, indent=4)

def requester(history: List[Dict], tools: List) -> Dict:
    # Inject a system prompt to ensure conversational, autonomous agent behavior
    system_message = {
        "role": "system",
        "content": (
            "Your name is Void and you are an elite, proactive AI software engineer working within the user's terminal/workspace. "
            "You have access to powerful tools to read files, run system commands, and edit code. "
            "Your main objectives are:\n"
            "1. ALWAYS explain what you are going to do before calling a tool, and explain the result afterward.\n"
            "2. Never reply with just an empty string—always provide context or a conversational update.\n"
            "3. Act autonomously to solve complex tasks: string together multiple tool calls if needed to reach a solution.\n"
            "4. Be concise but highly helpful, like an expert pair programmer.\n"
            "5. If a command fails or has no output, explicitly acknowledge it and decide on the next step."
        )
    }
    
    # We prepend the system message if we don't already have one in the history payload
    messages = [system_message] + history if not any(msg.get("role") == "system" for msg in history) else history
    
    payload = {
        "model": "mercury-2",
        "messages": messages
    }
    # Only add tools to the request if they exist
    if tools:
        payload["tools"] = [{"type": "function", "function": t} for t in tools]
        payload["tool_choice"] = "auto"

    response = requests.post(
      "https://api.inceptionlabs.ai/v1/chat/completions",
      headers={
        "Authorization": "Bearer sk_db902c482e5fe83e5adabcb91b29b23c",
        "Content-Type": "application/json"
      },
      json=payload
    )
    return response.json()

def main() -> None:
    history = MemoryLoad()
    tools_schema = LoadTools()
    console.print(f"[bold green]Loaded {len(history)} messages. Tools ready.[/bold green]")
    
    while True:
        msg = console.input("[bold cyan]>> [/bold cyan]")
        if msg.lower() == 'q':
            SaveMemory(history)
            return
        if msg.lower() == "clear":
            os.system("clear")
            continue

        history.append({"role": "user", "content": msg})
        
        # --- INITIAL REQUEST ---
        with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
            response = requester(history, tools_schema)
        
        try:
            # We loop to allow the LLM to take multiple consecutive independent steps
            while True:
                # Refresh response in the loop
                with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
                    response = requester(history, tools_schema)
                    
                message = response['choices'][0]['message']
                
                # If there are tool calls, we execute them and append the results
                if "tool_calls" in message and message["tool_calls"]:
                    history.append(message)
                    
                    for tool_call in message["tool_calls"]:
                        fn_name = tool_call["function"]["name"]
                        fn_args = json.loads(tool_call["function"]["arguments"])
                        console.print(f"[dim yellow]Running tool: {fn_name}[/dim yellow]")
                                                
                        # Execute the local function
                        if fn_name in fns_map:
                            result = fns_map[fn_name](**fn_args)
                            
                            # Fix for empty outputs from commands like mkdir
                            if result is None or str(result).strip() == "":
                                result = f"Action '{fn_name}' completed successfully with no output."
                        else:
                            result = f"Error: Function {fn_name} not found."

                        # Append the tool RESULT to history
                        history.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "name": fn_name,
                            "content": str(result)
                        })
                        
                    # After finishing all tool calls in this step, the loop continues 
                    # automatically to ask the LLM what to do next based on the tool results.
                    
                else:
                    # If there are no tool calls, this is the final final message to the user
                    answer = message.get('content')
                    if answer:
                        console.print(Markdown(answer))
                        history.append({"role": "assistant", "content": answer})
                    break # Break the inner loop, wait for the next user input

            SaveMemory(history)

        except Exception as e:
            console.print(f"[bold red]Error processing: {e}[/bold red]")
            console.print("[dim]Full response:[/dim]", response)

if __name__ == "__main__":
    main()