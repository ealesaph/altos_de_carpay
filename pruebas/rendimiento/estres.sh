#!/bin/sh
cd /app
DJANGO_SETTINGS_MODULE=altosDeCarpay.settings_estres gunicorn altosDeCarpay.wsgi:application \
  --bind 127.0.0.1:8001 --workers 3 --timeout 60 --log-level warning >/tmp/estres_gunicorn.log 2>&1 &
PID=$!
sleep 5
python pruebas/rendimiento/estres.py
RESULTADO=$?
kill $PID
exit $RESULTADO
