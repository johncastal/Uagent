import litellm
import asyncio
import json
import uuid
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from sys import platform

class UniversalAgent:
    def __init__(self, mcp_session: ClientSession, model_name="ollama/llama3.2"):
        self.model = model_name
        self.history = []
        self.mcp_session = mcp_session # The live connection to the server
        self.tools = []

    async def load_mcp_tools(self):
        """Asks the MCP server for its tools and formats them for the LLM"""
        mcp_tools_response = await self.mcp_session.list_tools()
        
        self.tools = []
        for tool in mcp_tools_response.tools:
            # Convert MCP Tool format to OpenAI/LiteLLM format
            self.tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            })
        print(f"Loaded {len(self.tools)} tools directly from the MCP Server!\n")

    async def think_and_act(self, prompt):
        messages = [{"role": "user", "content": prompt}]

        for i in range(5):
            response = await litellm.acompletion(
                model=self.model,
                api_base="http://localhost:11434",
                messages=messages + self.history,
                tools=self.tools
            )
            
            decision = response.choices[0].message
            decision_dict = decision.model_dump(exclude_none=True)
            
            if not decision.tool_calls:
                self.history.append(decision_dict)
                return decision.content 

            # Fix missing IDs for local models
            for tc in decision_dict.get("tool_calls", []):
                if not tc.get("id"):
                    tc["id"] = f"call_{uuid.uuid4().hex[:8]}"
            
            self.history.append(decision_dict)

            # 3. Execute REAL MCP Tools
            for tool_data in decision_dict.get("tool_calls", []):
                tool_id = tool_data["id"]
                tool_name = tool_data["function"]["name"]
                
                try:
                    args = json.loads(tool_data["function"]["arguments"])
                except json.JSONDecodeError:
                    args = {}

                print(f"⚙️ Agent is executing real MCP Tool: {tool_name} with {args}")

                try:
                    # Call the actual MCP server!
                    mcp_result = await self.mcp_session.call_tool(tool_name, arguments=args)
                    
                    # Extract the text from the MCP result (MCP returns a list of content blocks)
                    result_text = "\n".join([content.text for content in mcp_result.content if content.type == "text"])
                    print(f"✅ Tool returned {len(result_text)} characters of data.")
                    #print(result_text[:500] + ("\n...[truncated]" if len(result_text) > 500 else ""))
                    
                except Exception as e:
                    result_text = f"Error executing tool: {str(e)}"
                    print(f"❌ {result_text}")
                
                # Feed the real data back to the LLM
                self.history.append({
                    "role": "tool", 
                    "content": result_text, 
                    "tool_call_id": tool_id,
                    "name": tool_name
                })


async def main():
    
    # 1. Point the Agent to your new custom Python server
    if platform == "linux" or platform == "darwin":  # macOS or Linux
        # Use your virtual environment's Python to ensure it has the 'mcp' library
        command="/home/john/Documents/repos/venv/uagent_venv/bin/python"
        # The script we just created
        args=["/home/john/Documents/repos/Uagent/my_server.py"]
    else: # Windows
        command="C:\\Users\\castanedaj\\repos\\envs\\venv_uagent\\Scripts\\python"
        args=["C:\\Users\\castanedaj\\repos\\Uagent\\my_server.py"]

    server_params = StdioServerParameters(
        command=command,
        args=args
    )

    print("Starting Custom MCP Server...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            
            await session.initialize()
            agent = UniversalAgent(mcp_session=session)
            await agent.load_mcp_tools()
            
            # 6. Ask the agent to explore your documents!
            prompt = "Can you check what files are in my C:\\Users\\castanedaj\\repos\\Uagent folder? If you see any interesting text files, read one of them to me."
            print(f"User: {prompt}\n")
            
            result = await agent.think_and_act(prompt)
            print(f"\nFINAL ANSWER:\n{result}")

if __name__ == "__main__":
    asyncio.run(main())