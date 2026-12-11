FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY generate_data.py main.py ./
ENV PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2
CMD ["sh", "-c", "python generate_data.py && python main.py"]
