"""Idempotent synthetic tenant with a read-only public demo account."""
import asyncio
import uuid
from sqlalchemy import select
from app.core.config import settings
from app.core.security import get_password_hash
from app.database import AsyncSessionLocal, engine
from app.models import *  # Register all mapped tables.
from app.models.usuario import Usuario
from app.models.v2.organizacion import Organizacion
from app.modules.demo.service import DemoGeneratorService

SLUG = 'gbdev-portfolio-demo'
DEMO_EMAIL = 'demo@example.invalid'
DEMO_PASSWORD = 'DemoSoloLectura2026!'


async def seed():
    if settings.ENVIRONMENT not in ('portfolio', 'test'):
        raise RuntimeError('Synthetic seed only runs in portfolio/test environment')
    async with AsyncSessionLocal() as db:
        org = (await db.execute(select(Organizacion).where(Organizacion.slug == SLUG))).scalar_one_or_none()
        if org is None:
            if (await db.execute(select(Organizacion.id).limit(1))).first():
                raise RuntimeError('Synthetic seed requires an empty or previously initialized portfolio database')
            org = Organizacion(id=str(uuid.uuid4()), nombre='Fiordo Azul - Datos ficticios', slug=SLUG, activo=True, configuracion={'es_demo':True,'preset':'salmonera'})
            db.add(org)
            await db.flush()
        user = (await db.execute(select(Usuario).where(Usuario.email == DEMO_EMAIL))).scalar_one_or_none()
        if user is None:
            user = Usuario(id=str(uuid.uuid4()), nombre='Visitante de portafolio', email=DEMO_EMAIL,
                           password_hash=get_password_hash(DEMO_PASSWORD), codigo_empleado='DEMO-LECTURA',
                           rol='gerencia', id_organizacion=org.id, activo=True)
            db.add(user)
            await db.flush()
        if user.id_organizacion != org.id or user.rol != 'gerencia':
            raise RuntimeError('Existing demo account has unexpected membership or permissions')
        await db.commit()
        result = await DemoGeneratorService.generar_demo(db, preset='salmonera', id_organizacion_existente=org.id, id_usuario_demo=user.id)
        print('Portfolio seed:', result['status'], '- synthetic read-only tenant')
    await engine.dispose()


if __name__ == '__main__':
    asyncio.run(seed())
