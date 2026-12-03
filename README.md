# AXIOUS — Backend de inventario industrial

API de gestión de inventario desarrollada con Python, FastAPI, SQLAlchemy, PostgreSQL y Alembic. Su frontend asociado es [SalmonWise Inventory](https://github.com/Gueremy/salmonwise-inventory).

## Arquitectura y alcance

La API v2 organiza funcionalidades de sedes, zonas, ubicaciones, artículos, lotes, movimientos, reglas, alertas, importación, dashboard, BI, picking, layout, usuarios, roles y exportaciones. La autenticación se basa en JWT; la rama piloto actual utiliza PyJWT según `backend/requirements.txt`.

## Configuración local

Consultar `backend/.env.example`. Configurar PostgreSQL aislado, las URL de conexión, una clave JWT nueva y aleatoria (mínimo 32 caracteres), orígenes CORS y URL del frontend. Nunca reutilizar valores históricos ni exponer credenciales. Usar únicamente datos ficticios.

Desde `backend/`, con entorno virtual Python y dependencias instaladas:

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Verificar el punto de entrada y variables según la configuración del entorno. Consultar la documentación OpenAPI generada por FastAPI.

## Evidencias

- Rama candidata: `security/phase-1-pilot-config`, commit c0621ade.
- [CI del 3 de diciembre de 2026](https://github.com/Gueremy/AXIOUS/actions/runs/47176796932): exitoso.
- [Validación con PostgreSQL, Alembic y Pytest](https://github.com/Gueremy/AXIOUS/actions/runs/47176769959): exitosa.
- Las métricas de endpoints y pruebas del reporte de mayo de 2026 son históricas, no cifras actuales.

## Límites

La documentación y pruebas del backend no certifican una integración en vivo con el frontend ni un despliegue empresarial. Antes de una demo pública, comprobar autorización, aislamiento, migraciones, dependencias y flujos completos con datos sintéticos. No divulgar datos comerciales o secretos.
