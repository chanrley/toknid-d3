# Python + Node para Django e runner TS (subprocess)
FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1
ENV NODE_VERSION=20

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_${NODE_VERSION}.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && apt-get purge -y curl \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN cd /app/app/ts && npm ci 2>/dev/null || npm install

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
