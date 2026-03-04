from mcp.server.fastmcp import FastMCP
import os

# 1. Initialize the MCP Server
mcp = FastMCP("JohnsLocalServer")

# 2. Define a tool to list files in a directory
@mcp.tool()
def list_documents() -> str:
    """Lists all files and folders inside a specific local directory."""
    
    # Get the current working directory
    directory_path = os.getcwd()

    try:
        files = os.listdir(directory_path)
        if not files:
            return f"The directory {directory_path} is empty."
        return f"Files in {directory_path}:\n" + "\n".join(files)
    except FileNotFoundError:
        return f"Error: The directory {directory_path} does not exist."
    except Exception as e:
        return f"Error reading directory: {e}"

# 3. Define a tool to read the contents of a specific file
@mcp.tool()
def read_local_file(filepath: str) -> str:
    """Reads and returns the text content of a local file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            return f"Content of {filepath}:\n\n{content}"
    except Exception as e:
        return f"Error reading file {filepath}: {e}"

if __name__ == "__main__":
    # Start the server using standard input/output (stdio)
    # This is how the agent will communicate with it.
    mcp.run()