FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
ENV BOT_TOKEN=8155984006:AAFC68fPm6nx5_i_1LFlbHtvxDVbQaaS4r0
ENV ADMIN_ID=6150203482
ENV MANAGER_USERNAME=One_1_to_1_One
CMD ["python", "main.py"]
