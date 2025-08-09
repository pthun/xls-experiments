# FastAPI Server Scaffold

This is a minimal FastAPI backend scaffold with typed routes, a shared Pydantic models module, an `ai` placeholder for agent logic, and a `tools` layout for future FastMCP tools. No database is used; the app operates on the filesystem.

## Requirements
- Python 3.10+

## Setup & Run
```bash
cd server
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
pip install -U pip
pip install -r requirements.txt

# Run the dev server
uvicorn server.main:app --reload
```

## Project Structure
```
server/
  main.py                # FastAPI app entrypoint at package root
  app/
    routes/
      hello.py            # Example typed route
  shared/
    types.py              # Pydantic models shared across routes/services
  ai/
    agent.py              # Placeholder for agent invocation logic
  tools/
    fastmcp/              # Placeholder for FastMCP tools (scaffold only for now)
  requirements.txt
  README.md
```

## API
- POST /hello
  - Request: `{ "name": "Alice" }`
  - Response: `{ "message": "Hello, Alice!" }`


