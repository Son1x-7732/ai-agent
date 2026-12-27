import os
import subprocess


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:

    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = (
            os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs
        )

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        elif not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        elif not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        else:
            command = ["python", target_file_path]
            if args:
                command.extend(args)
            result = subprocess.run(
                command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30
            )

            output = []

            if result.returncode != 0:
                output.append(f"Process exited with code {result.returncode}")
            if not result.stdout and not result.stderr:
                output.append("No output produced")
            if result.stdout:
                output.append(f"STDOUT:\n{result.stdout}")
            if result.stderr:
                output.append(f"STDERR:\n{result.stderr}")
            return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = { 
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Execute Python files with optional arguments",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to file needed to run, relative to the working directory.",
                },
                "args": {
                    "type": "list[string] | None",
                    "description": "Optional arguments required to run the file."
                }
            },
            "required": ["file_path"]
        },
    },
}
