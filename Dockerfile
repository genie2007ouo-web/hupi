FROM python:3.12-slim

# 確保 Python 日誌即時輸出至 Railway 控制台，不卡緩衝區
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# 安裝系統層級的音訊處理與編譯相依套件
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 先升級 pip 並安裝最新套件（特別確保 yt-dlp 為最新版本）
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --upgrade -r requirements.txt

COPY . .

CMD ["python", "hupi.py"]