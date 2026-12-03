"""Talk to the Filesystem MCP server directly (no LLM) to prove the connection and tools work.
Usage: python mcp_probe.py <directory>"""
import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(root):
    params = StdioServerParameters(command="npx", args=["-y", "@modelcontextprotocol/server-filesystem", root])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]
            print(f"{len(tools)} tools:", ", ".join(sorted(tools)))
            allowed = await s.call_tool("list_allowed_directories", {})
            print("allowed:", allowed.content[0].text.strip())
            tree = await s.call_tool("directory_tree", {"path": root})
            names = sorted(n["name"] for n in json.loads(tree.content[0].text))
            print("top level:", names)
            readme = await s.call_tool("read_text_file" if "read_text_file" in tools else "read_file", {"path": f"{root}/mcp_probe.py", "head": 3})
            print("mcp_probe.py head:", readme.content[0].text.splitlines()[0])
            denied = await s.call_tool("list_directory", {"path": "/etc"})
            print("outside sandbox ->", "denied" if denied.isError or "denied" in denied.content[0].text.lower() else "ALLOWED?!")
            assert denied.isError or "denied" in denied.content[0].text.lower()
            assert "mcp_probe.py" in names
    print("FILESYSTEM MCP OK")

asyncio.run(main(sys.argv[1]))
