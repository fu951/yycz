# 多阶段构建：前端
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

# 复制依赖文件
COPY frontend/package*.json ./

# 安装依赖
RUN npm ci

# 复制源代码
COPY frontend/ .

# 构建生产版本
RUN npm run build

# 多阶段构建：后端
FROM python:3.12-slim AS backend-builder

WORKDIR /app/backend

# 复制依赖文件
COPY backend/requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制源代码
COPY backend/ .

# 生产镜像
FROM python:3.12-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    nginx \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# 复制前端构建结果
COPY --from=frontend-builder /app/frontend/dist /usr/share/nginx/html

# 复制后端代码
COPY --from=backend-builder /app/backend /app/backend

# 复制配置文件
COPY nginx.conf /etc/nginx/nginx.conf
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# 创建非root用户
RUN useradd -m -u 1000 youyuan && chown -R youyuan:youyuan /app

# 切换用户
USER youyuan

# 暴露端口
EXPOSE 80

# 启动服务
CMD ["supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
