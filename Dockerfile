FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "apify>=2"

COPY k_commerce_normalizer ./k_commerce_normalizer
COPY .actor ./.actor
COPY README.md ./

# MODE=api (default, REST on $PORT) | mcp (MCP streamable-http on :8765/mcp) | actor (Apify actor run)
ENV MODE=api
EXPOSE 8000 8765
CMD ["sh", "-c", "if [ \"$MODE\" = mcp ]; then python -m k_commerce_normalizer.mcp_server --http; elif [ \"$MODE\" = actor ] || [ -n \"$APIFY_IS_AT_HOME\" ]; then python -m k_commerce_normalizer.apify_main; else python -m k_commerce_normalizer.serve; fi"]
