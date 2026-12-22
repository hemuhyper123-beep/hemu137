FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY project1.py .

EXPOSE 8501

CMD ["python", "-m", "streamlit", "run", "project1.py", "--server.address=0.0.0.0", "--server.port=8501"]