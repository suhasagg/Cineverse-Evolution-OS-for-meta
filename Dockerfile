FROM python:3.12-slim
WORKDIR /app
RUN groupadd -g 10001 cineverse && useradd -u 10001 -g cineverse -M cineverse && mkdir /data && chown cineverse:cineverse /data
COPY cineverse ./cineverse
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CINEVERSE_HOST=0.0.0.0 CINEVERSE_DB=/data/cineverse.db
USER 10001:10001
EXPOSE 8080
CMD ["python","-m","cineverse"]
