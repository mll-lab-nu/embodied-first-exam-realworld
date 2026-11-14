# The agent's container: no robot code, no simulator; only Python, the client pins and the shipped client.
FROM python:3.12.14-slim
COPY client-requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/client-requirements.txt
COPY rcb_client.py rcb1.py /opt/tools/
COPY agent_demo.py /app/agent_demo.py
ENV PYTHONPATH=/opt/tools
WORKDIR /app
