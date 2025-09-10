import subprocess
import sys, os
from fastmcp import FastMCP

server = FastMCP("MCP Desktop Shell", include_tags=["shell"], instructions="Provides shell command execution capabilities. Use with caution.")


@server.tool(tags=["shell"])
def execute_shell_command(command: list[str]) -> dict[str, str | int]:
    """
    Execute a shell command and return its result as a JSON-safe dict.
    Works only with built-in shell commands.
    """
    try:
        # Debug log (safe: goes to stderr, not MCP stdout)
        print(f"[DEBUG] Executing command: {command}", file=sys.stderr)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            shell=True,
            encoding='cp1252',  # Encodage Windows par défaut
            errors='replace'
        )

        return {
            "stdout": result.stdout.strip() if result.stdout else "",
            "stderr": result.stderr.strip() if result.stderr else "",
            "exit_code": result.returncode
        }

    except subprocess.TimeoutExpired:
        return {
            "error": f"Timeout: command '{' '.join(command)}' took too long"
        }
    except FileNotFoundError:
        return {
            "error": f"Command not found: {command[0]}"
        }
    except Exception as e:
        return {
            "error": str(e)
        }


@server.tool(tags=["shell"])
def get_environment_variable(var_name: str) -> str:
    """Get the value of an environment variable."""
    return os.getenv(var_name, f"Environment variable '{var_name}' not found.")


@server.tool(tags=["shell"])
def run_program(command: str, args: list[str] | None= None) -> dict[str, str | int]:
    """Run a script with specified arguments. Return the script's output or error message."""
    import os

    full_command = [command] + args if args else [command]

    try:
        # Utilise un nouveau groupe de processus pour isolation complète
        startupinfo = None
        creationflags = 0
        
        if os.name == 'nt':  # Windows
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
        
        # Exécution avec isolation maximale
        result = subprocess.run(
            full_command,
            timeout=15,
            capture_output=True,
            text=True,
            shell=False,
            stdin=subprocess.DEVNULL,
            encoding='utf-8',
            errors='replace',
            startupinfo=startupinfo,
            creationflags=creationflags,
            cwd=os.getcwd()  # Assure le bon répertoire de travail
        )

        return {
                "stdout": result.stdout.strip() if result.stdout else "",
                "stderr": result.stderr.strip() if result.stderr else "",
                "exit_code": result.returncode
            }
    
    except subprocess.TimeoutExpired:
        return { "error": f"Timeout: command '{' '.join(command)}' took too long" }

    except FileNotFoundError:
        return { "error": f"Program '{command}' not found. Check if it's installed and in PATH." }
    
    except PermissionError:
        return { "error": f"Permission denied to execute '{command}'" }

    except Exception as e:
        return { "Unexpected error": str(e) }


if __name__ == "__main__":
    server.run(transport="stdio")
    #print(execute_shell_command(["./Hello_World.py"]))
    #print(run_program("uv", ["run","hello_world.py"]))