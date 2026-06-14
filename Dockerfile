FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy package and other files
COPY public_cam_optimization/ ./public_cam_optimization/
COPY media_data.csv ./
COPY README.md ./

EXPOSE 8501

CMD ["streamlit", "run", "public_cam_optimization/ui.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
