from google.genai import types
import os


def get_files_info(working_directory: str, directory: str = ".") -> str:
    working_dir_abs = os.path.abspath(working_directory)
    print(working_dir_abs)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if valid_target_dir == False:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'    
    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'
    
    items_info = []
    
    # entries = list(os.scandir(target_dir))
    # entries.sort(key=lambda entry: entry.name)
    # for entry in entries:
    #     name = entry.name
    #     file_size = entry.stat().st_size
    #     is_dir = entry.is_dir()
    #     items_info.append(f'- {name}: file_size={file_size} bytes, is_dir={is_dir}')
        
    
    names = os.listdir(target_dir)
    names.sort()
    for name in names:
        item_path = os.path.join(target_dir, name)
        file_size = os.path.getsize(item_path)
        is_dir = os.path.isdir(item_path)
        items_info.append(f"- {name}: file_size={file_size} bytes, is_dir={is_dir}")
    return "\n".join(items_info)


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING, # Must be a text string
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)