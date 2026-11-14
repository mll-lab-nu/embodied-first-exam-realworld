# The robot bridge (trusted, outside the agent's network namespace). A real cell: the vendor SDK / ROS 2 here.
FROM python:3.12.14-slim
RUN pip install --no-cache-dir numpy==2.5.3
COPY bridge.py /opt/rr/bridge.py
WORKDIR /opt/rr
CMD ["python", "-u", "/opt/rr/bridge.py"]
