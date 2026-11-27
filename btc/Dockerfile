# BTC 实时价格网页 - Docker 部署
FROM nginx:alpine

# 复制静态网页到 Nginx 默认目录
COPY index.html /usr/share/nginx/html/

# 暴露 80 端口
EXPOSE 80

# 启动 Nginx
CMD ["nginx", "-g", "daemon off;"]
