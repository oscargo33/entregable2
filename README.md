# Unitec Big Data - Gyrkin Dynamics MVP

Proyecto MVP con backend FastAPI + SQLAlchemy + SQLite y vistas HTML (Dashboard, Maquinas, Produccion, Detalle de Orden).

## Requisitos

- Docker
- Docker Compose

## Arranque rapido

1. Levantar servicios:

```bash
docker compose up -d
```

2. Abrir aplicacion:

- Dashboard: http://127.0.0.1:8080/
- Maquinas: http://127.0.0.1:8080/machines
- Produccion: http://127.0.0.1:8080/production

3. Ver estado:

```bash
docker compose ps
```

## Variables de entorno (backend)

Estas variables se configuran en `docker-compose.yml` para el servicio `backend`.

### CORS_ALLOWED_ORIGINS

Lista separada por comas con los origenes permitidos para CORS.

Ejemplo (desarrollo local):

```text
CORS_ALLOWED_ORIGINS=http://127.0.0.1:8080,http://localhost:8080,http://127.0.0.1:3001,http://localhost:3001
```

Notas:

- Si incluyes `*`, el backend desactiva `allow_credentials` automaticamente por compatibilidad.
- En produccion, define solo dominios concretos.

### AUTO_SEED

Controla si se ejecuta siembra automatica de datos al iniciar el backend.

Valores aceptados para habilitar: `1`, `true`, `yes`, `on`.

Ejemplos:

```text
AUTO_SEED=0
AUTO_SEED=1
```

Recomendacion:

- Desarrollo: `AUTO_SEED=0` (evita regeneraciones no deseadas).
- Entornos de demo controlada: `AUTO_SEED=1` solo cuando sea necesario.

## Healthcheck

El backend usa un healthcheck interno por Python (sin dependencia de `curl`) contra:

- `http://localhost:8000/`

Verificar estado:

```bash
docker compose ps --status running
```

## Endpoints utiles

- `GET /api/metrics`
- `GET /api/machines`
- `GET /api/production/overview`
- `GET /api/production/orders`
- `GET /api/production/orders/{order_id}`

## Calidad UI y accesibilidad

Se agrego una canalizacion de calidad visual y accesibilidad para evitar regresiones.

### Niveles de cumplimiento definidos

- Texto pequeno (<= 14px): objetivo AAA, contraste minimo 7:1.
- Texto normal (> 14px): minimo AA, contraste 4.5:1.
- Estados visuales criticos (warning/error/focus): objetivo AAA en etiquetas y foco visible por teclado.

### Scripts disponibles

Ejecutar desde `frontend/`:

```bash
npm run audit:contrast
npm run audit:keyboard
npm run audit:visual
```

Descripcion:

- `audit:contrast`: valida contraste en Dashboard, Produccion, Maquinas y Detalle de Orden.
- `audit:keyboard`: valida foco navegable y visible con teclado.
- `audit:visual`: compara capturas actuales vs baseline en `frontend/scripts/ui/baseline`.

### CI

Existe workflow en `.github/workflows/ui-quality.yml` que ejecuta:

- build local de CSS Tailwind para plantillas
- auditoria de contraste
- auditoria de teclado
- regresion visual y artefactos

### Tailwind local para plantillas backend

Las vistas del backend ya no dependen de `cdn.tailwindcss.com`.

Generar CSS local (si modificas clases Tailwind):

```bash
cd frontend
npx tailwindcss -i ../dashboard/static/css/tailwind.input.css -o ../dashboard/static/css/tailwind-dashboard.css --minify --content "../dashboard/templates/**/*.html"
```

## Notas de operacion

- La base de datos SQLite esta en `dashboard/gyrkin_dynamics.db`.
- Si cambias variables de entorno en Compose, recrea backend:

```bash
docker compose up -d --force-recreate backend
```
