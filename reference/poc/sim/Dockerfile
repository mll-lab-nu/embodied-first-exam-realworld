# The real-robot shim (trusted): the shared eai-standard 2.2 layer copied unchanged + the robot adapter server.py.
FROM python:3.12.14-slim
RUN pip install --no-cache-dir numpy==2.5.3 imageio==2.37.0 imageio-ffmpeg==0.6.0
COPY rcb_limited.py rcb1.py run.sh server.py /srv/
WORKDIR /srv
