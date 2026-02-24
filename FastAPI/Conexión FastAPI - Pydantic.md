```
	from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
# Importamos tus esquemas (El Guardia de Seguridad)
from app.schemas.user import UserCreate, UserCreateResponse
# Importamos tu modelo de base de datos (La Bóveda)
from app.models.user import Usuario
# Asumimos que tienes una función para obtener la sesión de la BD
from app.db.database import get_db

# Creamos el enrutador (La ventanilla del banco para los usuarios)
router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

# =====================================================================
# EL ENDPOINT (El Cajero)
# FASE 5 (Salida): Aquí definimos el colador de salida (response_model)
# status_code=201 le dice a internet: "Éxito, recurso creado"
# =====================================================================
@router.post("/registro", response_model=UserCreateResponse, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario_in: UserCreate, db: Session = Depends(get_db)):
    
    # FASE 1: LA PUERTA AUTOMÁTICA
    # Si el código llegó a esta línea 20, significa que Pydantic ya validó 
    # que el email tiene '@' y que las contraseñas miden entre 8 y 64 caracteres.
    
    # FASE 2: LAS REGLAS DE NEGOCIO (Sentido Común)
    # 2.1 Verificar que las contraseñas coincidan
    if usuario_in.password != usuario_in.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Las contraseñas no coinciden. Intenta de nuevo."
        )
        
    # 2.2 Escanear la base de datos para ver si el email ya existe
    # (Hacemos un SELECT a la tabla Usuarios filtrando por email)
    usuario_existente = db.query(Usuario).filter(Usuario.email == usuario_in.email).first()
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este correo ya está registrado en nuestro banco."
        )
        
    # FASE 3: TRANSFORMACIÓN Y SEGURIDAD (El Blindaje)
    # Aquí usaríamos una librería como 'passlib' para hacer el hash real.
    # Por ahora lo simulamos:
    password_encriptada = f"hash_seguro_de_{usuario_in.password}"
    
    # FASE 4: LA TRANSACCIÓN (SQLAlchemy)
    # usuario_in.model_dump(exclude={'confirm_password'}) extrae los datos limpios de Pydantic.
    # Gracias a tu 'exclude=True' en Pydantic, confirm_password no intenta entrar a la BD.
    nuevo_usuario_db = Usuario(
        email=usuario_in.email,
        password=password_encriptada,
        estado="activo", # Suponiendo que tu modelo espera un estado inicial
        rol="cliente"    # Suponiendo que tu modelo espera un rol inicial
    )
    
    db.add(nuevo_usuario_db)     # Metemos el paquete a la bóveda
    db.commit()                  # Cerramos la puerta (Guardar)
    db.refresh(nuevo_usuario_db) # Postgres nos devuelve el objeto con su nuevo ID (ej: ID 1)
    
    # FASE 5: EL COLADOR EN ACCIÓN
    # Devolvemos el objeto SQLAlchemy gigante (que tiene la contraseña adentro).
    # FastAPI mira el 'response_model' de arriba, le arranca la contraseña, 
    # y solo envía el 'id' y el 'estado' por internet.
    return nuevo_usuario_db

```