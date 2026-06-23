import os
from google.genai import types

def write_file(working_directory: str, file_path: str, content: str) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
    
    valid_target = os.path.commonpath([working_dir_abs, target_file_abs]) == working_dir_abs
    if not valid_target:
        return f"Error: Cannot write to '{file_path}' as it is outside the permitted working directory"
    
    if os.path.isdir(target_file_abs):
        return f"Error: Cannot write to '{file_path}' as it is a directory"
    
    try:
        parent_dir = os.path.dirname(target_file_abs)
        os.makedirs(parent_dir, exist_ok=True)
        
        with open(target_file_abs, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote '{content}' to '{file_path}' ({len(content)} characters written)"    
    except Exception as e:
        return f"Error: {str(e)}"
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites specified text content to a target file path",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path of the file to write or overwrite",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The full text contents to write into the file",
            ),
        },
        required=["file_path", "content"],
    ),
)