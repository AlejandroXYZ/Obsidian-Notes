#db #sqlalchemy

1. *Definir Bases y Convenciones*
2. *Crear clases mixins*
3. *Crear Modelos base heredando los mixins y bases*
4. *Definir Clases Enum*
5. *Definir ForeignKeys a los Modelos*
6. *Definir Back_Populates*



## Recomendación:

Crear indices para Foreign Keys y columnas donde se usará    ` WHERE "column"`



## Definir las bases y las convenciones

	No dejar que SQLAlchemy decida los nombres de las restricciones al azar, se define un **naming convention** para evitar problemas de migración con Alembic


#### Código Base:

```
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Convención para nombres automáticos de índices y constraints
POSTGRES_NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",  #index
    "uq": "uq_%(table_name)s_%(column_0_name)s",   #unic
    "ck": "ck_%(table_name)s_%(constraint_name)s",  #check
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s", #foraignkey 
    "pk": "pk_%(table_name)s"  # llave primaria
}

class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)

```



## Uso de Mixins para reutilización de código

```
from datetime import datetime, timezone
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column

class TimestampMixin:

    """Añade marcas de tiempo automáticas a cualquier modelo."""
    
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), 
        default=lambda: datetime.now(timezone.utc)
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now(),
        default=lambda: datetime.now(timezone.utc)
    )

```




## Modelo de datos final


```
from typing import List, Optional
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Relación senior: siempre usa back_populates en lugar de backref
    posts: Mapped[List["Post"]] = relationship(back_populates="author", cascade="all, delete-orphan")

class Post(Base, TimestampMixin):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str]
    
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    author: Mapped["User"] = relationship(back_populates="posts")

```





### Valores permitidos

    rol: Mapped[str] = mapped_column(String(8),CheckConstraint("rol IN ('cliente','admin')")




