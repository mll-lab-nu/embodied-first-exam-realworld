# Robot-PC image for the MuJoCo cover_blocks test rig (CPU only, offscreen OSMesa rendering).
#   docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks
#   docker run --rm --cpus 4 -m 8g -v $PWD/out:/out rw-testbed-mujoco:local python selftest.py --out /out
FROM python:3.12.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends libosmesa6 libgl1 \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir mujoco==3.3.7 numpy==2.2.6 pillow==11.3.0 PyOpenGL==3.1.10 requests==2.32.3
ENV MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa PYTHONUNBUFFERED=1
COPY . /opt/testbed/mujoco_cover_blocks/
WORKDIR /opt/testbed/mujoco_cover_blocks
CMD ["python", "selftest.py", "--out", "/out"]
