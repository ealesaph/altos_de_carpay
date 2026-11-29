FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html

RUN echo 'server { \
    listen 80; \
    location / { \
        root /usr/share/nginx/html; \
        index index.html; \
        try_files $uri $uri/ /index.html; \
    } \
    location /api/ { \
        proxy_pass http://backend:8000/api/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $remote_addr; \
    } \
    location /admin/ { \
        proxy_pass http://backend:8000/admin/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $remote_addr; \
    } \
    location /static/ { \
        proxy_pass http://backend:8000/static/; \
        proxy_set_header Host $host; \
    } \
    location /media/ { \
        proxy_pass http://backend:8000/media/; \
        proxy_set_header Host $host; \
    } \
}' > /etc/nginx/conf.d/default.conf

RUN apk add --no-cache openssl \
 && mkdir -p /etc/nginx/certs \
 && openssl req -x509 -nodes -days 825 -newkey rsa:2048 \
    -keyout /etc/nginx/certs/carpay.key -out /etc/nginx/certs/carpay.crt \
    -subj "/C=CL/O=Altos de Carpay/CN=localhost" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

RUN echo 'server { \
    listen 443 ssl; \
    http2 on; \
    server_name localhost; \
    ssl_certificate /etc/nginx/certs/carpay.crt; \
    ssl_certificate_key /etc/nginx/certs/carpay.key; \
    ssl_protocols TLSv1.2 TLSv1.3; \
    ssl_prefer_server_ciphers on; \
    add_header X-Content-Type-Options "nosniff" always; \
    add_header X-Frame-Options "DENY" always; \
    add_header Referrer-Policy "same-origin" always; \
    location / { \
        root /usr/share/nginx/html; \
        index index.html; \
        try_files $uri $uri/ /index.html; \
    } \
    location /api/ { \
        proxy_pass http://backend:8000/api/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Forwarded-Proto https; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $remote_addr; \
    } \
    location /admin/ { \
        proxy_pass http://backend:8000/admin/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Forwarded-Proto https; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $remote_addr; \
    } \
    location /static/ { \
        proxy_pass http://backend:8000/static/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Forwarded-Proto https; \
    } \
    location /media/ { \
        proxy_pass http://backend:8000/media/; \
        proxy_set_header Host $host; \
        proxy_set_header X-Forwarded-Proto https; \
    } \
}' > /etc/nginx/conf.d/https.conf

EXPOSE 80 443

CMD ["nginx", "-g", "daemon off;"]
