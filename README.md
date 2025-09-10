# Mistral-Desktop-Helper

---

## Multi-MCP application

![Background](./references/background-img.png)


## 🚇 Why this project ?

## Model Context Protocol
### MCP

The Model Context Protocol (MCP) is a lightweight communication protocol designed to facilitate interactions between modular components in a distributed system. It enables seamless data exchange and task coordination by standardizing the way components communicate. MCP servers are typically used in scenarios such as managing microservices, orchestrating workflows, or integrating heterogeneous systems, ensuring scalability and maintainability in complex architectures.

### Run MCP separatly

It could be a good pratice

```sh
uv run mcp-servers\server_files.py
```

```sh
mcp dev mcp-servers\server_files.py
```

### Tools

Files:
 - **pwd:** (Return the current working directory.)
 - **create_project_directory:** (Create a new project directory.)
 - **read_file:** (Read the contents of a file.)
 - **write_file:** (Write content to a file.)
 - **create_file:** (Create a new file with optional content.)
 - **append_to_file:** (Append content to an existing file.)
 - **edit_file:** (Edit a file by replacing old content with new content.)
 - **delete_file:** (Delete a file.)
 - **list_directory:** (List files in a directory.)

Shell:
 - **execute_shell_command:** (Execute a shell command and return its result as a JSON-safe dict.
Works only with built-in shell commands.)
 - **get_environment_variable:** (Get the value of an environment variable.)
 - **run_program:** (Run a script with specified arguments. Return the script's output or error message.)

HTTP:
 - **fetch_url:** (Fetch the content of a URL and return its text.)

</br>

## 🔧 Technology
- FastMCP (MCP server)
- Mistralai (api Mistral)
- MCP (run mcp)

## ⚡ Quick Start

**Install `uv` package manager (recommended)**

Linux / MacOS
```sh
brew install uv
```

Windows:
```sh
winget install uv
```

Verify your version:
```sh
uv --version
```

You should have something like that :
```sh
uv --version
> uv 0.8.15 (8473ecba1 2025-09-03)
```

---

**1. Create venv and install dependencies**

With `uv`
```sh
uv venv #Create env
uv add -r requirements.txt #Install packages
```

With `pip`
```sh
python -m venv venv #Create env

# Linux / MacOS:
source venv/bin/activate
# Windows:
.\venv\Scripts\activate

pip install -r requirements.txt #Install packages
```

---

**2. Set your API_KEY**

- Create your Mistral api key [here](https://console.mistral.ai/api-keys)
- Create a custom Agent [here](https://console.mistral.ai/build/agents)

clone `.env.example`

```sh
mv .env.example .env
```

and set your api_key var `.env`
```sh
MISTRAL_API_KEY = <your_mistral_api_key>
AGENT_ID = <your_mistral_agent_id>
```

---

**3. You are good to try it!**

Now, run main script:
```sh
python main.py
```

</br>

## 🔗 How To Connect MCP (with stdio) ?

`mcp.json`
```sh
{
    "mcpServers": {
        "files_local": {
            "command": "uv",
            "args": [
                "--directory",
                "your/path/mcp-servers",
                "run",
                "server_files.py"
            ]
        },
    }
}
```

</br>

## 📜 License
MIT

## 👤 Author
Mathéo Vovard < MathVov.91@outlook.fr >