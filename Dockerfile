FROM python:3.12-alpine

WORKDIR /app
COPY app/ /app/

ENV PORT=8700 \
    DATA_DIR=/data

EXPOSE 8700
CMD ["python", "-u", "/app/server.py"]
