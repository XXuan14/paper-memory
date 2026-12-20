# Paper Memory 的 MCP server（stdio，不開網路埠）。用法見 README §7。
#   docker build -t paper-memory .
#   docker run -i --rm --network none paper-memory
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements-mcp.txt .
RUN pip install --no-cache-dir -r requirements-mcp.txt

# 只放筆記和程式。論文全文（papers/）有版權，不放進 image：見 .dockerignore
COPY tools/ tools/
COPY vault/ vault/

USER nobody
ENTRYPOINT ["python", "tools/mcp_server.py"]
