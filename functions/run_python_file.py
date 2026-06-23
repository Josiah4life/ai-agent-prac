import os
import subprocess
from google.genai import types

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
    
    valid_target = os.path.commonpath([working_dir_abs, target_file_abs]) == working_dir_abs
    if not valid_target:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_file_abs):
        return f'Error: "{file_path}" does not exist or is not a regular file'
        
    if not target_file_abs.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    command = ["python", target_file_abs]
    if args is not None:
        command.extend(args)
        
    try:
        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output_parts = []
        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")
            
        if not result.stdout.strip() and not result.stderr.strip():
            return "No output produced"
        
        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout.strip()}")
            
        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr.strip()}")
        return "\n".join(output_parts)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file script and returns its execution output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path of the Python file to run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY, # This specifies it's a list
                items=types.Schema(type=types.Type.STRING), # Elements in the list are strings
                description="Optional list of string arguments to pass to the script execution",
            ),
        },
        required=["file_path"],
    ),
)