import httpx

url = "http://127.0.0.1:8000/api/chat/stream"
params = {"message": "Tell me a short story about an AI.", "thread_id": "test_session_1"}

print("Connecting to SSE stream...")

# Connect using a streaming client
with httpx.Client() as client:
    with client.stream("GET", url, params=params) as response:
        for line in response.iter_lines():
            if line:
                # SSE lines start with "data: " or "event: "
                if line.startswith("data:"):
                    token = line.replace("data:", "").strip()
                    
                    if token == "[DONE]":
                        print("\n\n--- Stream finished ---")
                        break
                        
                    print(token, end="", flush=True)