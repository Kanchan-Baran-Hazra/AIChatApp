from langchain_mcp_adapters.client import MultiServerMCPClient

client=MultiServerMCPClient(
    {
        "my_api_server":{
            "url":"http://127.0.0.1:8000/mcp",
            "transport":"streamable-http"
        }
    }
)