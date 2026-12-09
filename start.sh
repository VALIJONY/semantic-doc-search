#!/bin/sh
# Bitta buyruqda ishga tushirish
[ -f .env ] || cp .env.example .env
docker compose up -d --build || exit 1
PORT=$(grep '^WEB_PORT=' .env | cut -d= -f2)
echo "Tayyor: http://localhost:${PORT:-8000}"
