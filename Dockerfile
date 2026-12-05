FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/* && groupadd -g 10001 cineverse && useradd -u 10001 -g cineverse -M cineverse && mkdir /data && chown cineverse:cineverse /data
COPY cineverse ./cineverse
COPY examples ./examples
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CINEVERSE_HOST=0.0.0.0 CINEVERSE_DB=/data/cineverse.db
USER 10001:10001
EXPOSE 8080
CMD ["python","-m","cineverse"]
