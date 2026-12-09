FROM python:3.11-slim

WORKDIR /app

# 安裝 ffmpeg、編譯工具與 nodejs（供 yt-dlp 解析 YouTube）
RUN apt-get update && apt-get install -y \
    ffmpeg \
    build-essential \
    nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "hupi.py"]