FROM python:3.12-alpine AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine
LABEL org.bstu.course="RSIOT"
ARG VERSION=0.1.0
ENV APP_VERSION=${VERSION} PORT=8122 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=build /install /usr/local
COPY src/main.py .
USER 10001:10001
EXPOSE 8122
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port \"$PORT\""]
