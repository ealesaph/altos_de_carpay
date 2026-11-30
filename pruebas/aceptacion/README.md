# Pruebas de aceptación

Comprueban los criterios de aceptación de las historias HU-01 a HU-09 y de los requisitos
RNF-01 (usabilidad), RNF-02 (seguridad), RNF-03 (disponibilidad) y RNF-05 (compatibilidad).
Un navegador Chromium (Playwright) recorre la web como visitante, cliente y administrador; las
funciones del anfitrión (app Android) se prueban con los mismos servicios de la API que usa la app.

## Ejecutar

Con el sistema levantado (`docker compose up -d`), desde la raíz del proyecto:

```powershell
powershell -ExecutionPolicy Bypass -File pruebas\aceptacion\ejecutar_aceptacion.ps1
```

El script construye la imagen `carpay-aceptacion`, ejecuta la prueba en la red `carpay_network`
y copia los resultados a la carpeta del escritorio **«prueba de aceptación»**
(se puede cambiar con `-Destino "C:\otra\carpeta"`). Devuelve código 0 si todo se aprueba.

| Archivo | Para qué sirve |
|---|---|
| `prueba_aceptacion.py` | Los 20 criterios (ACE-01 a ACE-20), capturas y resultados |
| `ejecutar_aceptacion.ps1` | Construye la imagen, ejecuta y copia los resultados |
| `Dockerfile`, `requisitos.txt` | Imagen de Playwright + Django + openpyxl |

## Resultados

- `pruebas/resultados/aceptacion_<fecha>/`: `salida_consola.txt`, `resultados_aceptacion.json`,
  el Excel descargado y la carpeta `capturas/`.
- En el escritorio: `resultados/`, `evidencia/` y la documentación.

Notas: la prueba adelanta la hora de la reserva en la base de datos para probar check-in y
sobretiempo sin esperar; deja un cliente, un personal administrativo y una reserva de prueba.
