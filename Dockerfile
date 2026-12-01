FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    CHARTPROOF_DATA_DIR=/tmp/chartproof-data \
    OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 10001 --create-home chartproof
WORKDIR /srv
COPY ChartProof-Source.zip .
RUN python -m zipfile -e ChartProof-Source.zip /srv \
    && python -m pip install --no-cache-dir -r /srv/ChartProof/requirements.lock \
    && python -m pip check
COPY host_demo.py /srv/ChartProof/host_demo.py
WORKDIR /srv/ChartProof
USER chartproof
CMD ["sh", "-c", "exec python -m uvicorn host_demo:app --host 0.0.0.0 --port ${PORT:-10000} --limit-concurrency 12 --no-access-log"]
