FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV HHI_API_TOKEN=change-me
EXPOSE 8090
CMD ["python","runtime/api/governance_api.py"]
