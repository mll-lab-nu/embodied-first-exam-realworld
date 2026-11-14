# Relay container: replaces the simulator. It forwards the agent's requests to the robot service unchanged
# (reference/relay/relay.py, same file).
FROM docker.io/library/python:3.12.14-slim@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f
COPY relay.py /srv/relay.py
CMD ["python3", "/srv/relay.py", "serve"]
