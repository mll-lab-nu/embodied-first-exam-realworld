# The cell's live monitor (trusted, cell side). Reads the bridge's scene camera read-only, records, serves viewers.
FROM python:3.12.14-slim
RUN pip install --no-cache-dir numpy==2.5.3 pillow==12.3.0
COPY monitor.py /opt/rr/monitor.py
CMD ["python", "-u", "/opt/rr/monitor.py"]
