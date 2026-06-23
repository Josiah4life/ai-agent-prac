import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory: str, file_path: str) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))   
    
    valid_target_dir = os.path.commonpath([working_dir_abs, target_file_abs]) == working_dir_abs
    if not valid_target_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'   
    if not os.path.isfile(target_file_abs):
        return f'Error: File not found or is not a regular file: "{file_path}"'
     
    try:
        with open(target_file_abs, 'r', encoding='utf-8') as f:
            content = f.read(MAX_CHARS)
            
            if f.read(1):
                content += f'\n...File "{file_path}" truncated at {MAX_CHARS} characters'
        return content
    except Exception as e:
        return f"Error: {str(e)}"
    
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the full text content of a specified file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path of the file to read",
            ),
        },
        required=["file_path"],
    ),
)