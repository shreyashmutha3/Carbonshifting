FROM python:3.12-slim as builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir streamlit requests pandas

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY frontend/ /app/frontend/
ENV PATH=/root/.local/bin:$PATH

EXPOSE 8501
CMD ["streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.enableCORS=false", "--server.enableXsrfProtection=false"]
