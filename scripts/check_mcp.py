"""Run with the MCP environment's Python while the Blender Lab add-on is listening."""
import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    exe = Path(sys.executable).with_name("blender-mcp.exe" if sys.platform == "win32" else "blender-mcp")
    async with stdio_client(StdioServerParameters(command=str(exe))) as pipes:
        async with ClientSession(*pipes) as session:
            server = await session.initialize()
            print(server.serverInfo.name, server.serverInfo.version)
            tools = (await session.list_tools()).tools
            print([t.name for t in tools])
            for tool in tools:
                if tool.name == "get_objects_summary" and not tool.inputSchema.get("required"):
                    result = await session.call_tool(tool.name, {})
                    print(result.content[0].text[:500])
                    if result.isError:
                        raise RuntimeError("Check Blender's MCP add-on and local port")
                    return
            print([(t.name, t.inputSchema) for t in tools if "python" in t.name or "scene" in t.name])
            raise RuntimeError("No matching scene inspection tool")


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(check(), 25))
