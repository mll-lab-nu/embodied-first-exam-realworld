# The AI container: Python, the client pins of every EFE standard task, the robot client rw_client.py and the target
# picture with its licence notice. No robot code, nothing of the judges.
FROM docker.io/library/python:3.12.14-slim@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f
COPY client-requirements.txt /tmp/client-requirements.txt
RUN pip install --no-cache-dir -r /tmp/client-requirements.txt
COPY rw_client.py /opt/tools/rw_client.py
COPY efe_mcp /opt/tools/efe_mcp
COPY target.png NOTICE-exemplar.md ARPHICPL.TXT /app/task/
ENV PYTHONPATH=/opt/tools
RUN mkdir -p /app/output
WORKDIR /app
