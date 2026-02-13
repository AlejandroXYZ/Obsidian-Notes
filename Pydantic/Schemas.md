#schema #pydantic 


Los esquemas no son contenedores de datos sino **capas de integridad de dominio**


### Prácticas Senior:

1. *Uso de Annoted para no repetir código*

	Usa `Annotated` para crear tipos personalizados que puedas reutilizar en múltiples schemas, manteniendo el código **DRY** (Don't Repeat Yourself)


```
from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints

# Tipo reutilizable con validación integrada

Username = Annotated[
    str, 
    StringConstraints(min_length=3, max_length=20, pattern=r"^[a-z0-9]+$")
]

class UserSchema(BaseModel):
    username: Username
    backup_username: Username | None = None
```


2. *Validadores de Modelos para lógica compleja*

	Cuando la validez de un campo depende de otro (ej: la contraseña no puede ser igual al email), usa validadores de modelo.

```
	from pydantic import BaseModel, model_validator

	class RegisterSchema(BaseModel):
    password: str
    confirm_password: str

    @model_validator(mode='after')
    def check_passwords_match(self) -> 'RegisterSchema':
        if self.password != self.confirm_password:
            raise ValueError("Las contraseñas no coinciden")
        return self
```


 3. *Inmutabilidad y Estrictez*

En entornos profesionales, quieres que tus objetos de datos sean predecibles:

- **`frozen=True`**: Convierte el schema en inmutable (como una `namedtuple`), facilitando el debugging y permitiendo que sea "hashable".

- **`extra='forbid'`**: Evita que el cliente envíe datos que no has definido, protegiendo tu lógica de negocio.

```
class PaymentSchema(BaseModel):
    model_config = {
        "frozen": True,
        "extra": "forbid",
        "str_strip_whitespace": True  # Limpieza automática de strings
    }
    amount: float
    currency: str
```


4. *Separación de Schemas (In vs. Out)*

Nunca uses el mismo schema para recibir datos (Request) y para enviarlos (Response/DB).

- **`UserCreate`**: Incluye el password.
- **`UserPublic`**: Excluye el password y el ID interno.

Esto se logra mediante la herencia o usando el Serialization Guide de Pydantic para ocultar campos sensibles con `Field(exclude=True)`.



5. Documentación Enriquecida para APIs

Aprovecha que Pydantic alimenta a **Swagger/OpenAPI**. Un schema senior describe el "por qué" y da ejemplos reales.

python

```
class ProductSchema(BaseModel):
    sku: str = Field(
        ..., 
        examples=["ELEC-12345"],
        description="Identificador único del producto en formato de almacén"
    )
```



6. Uso de `Computed Fields`

Si necesitas campos derivados que no se guardan en la DB pero se envían al cliente, usa el decorador `@computed_field`.

python

```
from pydantic import BaseModel, computed_field

class Item(BaseModel):
    price: float
    tax: float

    @computed_field
    def total_price(self) -> float:
        return self.price + self.tax
```



## Código Senior Base:


```
from datetime import datetime
from typing import Annotated, Optional
from uuid import UUID, uuid4

from pydantic import (
    BaseModel, 
    ConfigDict, 
    EmailStr, 
    Field, 
    StringConstraints, 
    computed_field, 
    model_validator
)

# 1. REUTILIZACIÓN (Senior DRY): Definimos tipos personalizados con Annotated.
# Esto centraliza la validación de un "Username" en toda la app.
Username = Annotated[
    str, 
    StringConstraints(min_length=3, max_length=20, pattern=r"^[a-z0-9_]+$")
]



class UserBase(BaseModel):

    """
    Schema base con configuración de rigor.
    """
    
    # 2. CONFIGURACIÓN DEL MODELO: 
    
    model_config = ConfigDict(
        from_attributes=True,      # Permite compatibilidad con ORMs (SQLAlchemy)
        
        str_strip_whitespace=True, # Limpia espacios accidentales en strings
        extra="forbid",            # Prohíbe campos no definidos (Seguridad)
        frozen=False               # False en Base para permitir herencia flexible
    )

    email: EmailStr = Field(..., description="Correo electrónico validado")
    username: Username



class UserCreate(UserBase):
    """Schema para entrada de datos (Registro)"""
    
    password: str = Field(..., min_length=12, description="Password robusto")
    confirm_password: str = Field(..., exclude=True) # exclude=True lo saca del .model_dump()

    # 3. VALIDACIÓN CRUZADA: Lógica que depende de varios campos
    
    @model_validator(mode="after")
    def verify_password_match(self) -> "UserCreate":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
        
        

class UserResponse(UserBase):
    """Schema para salida de datos (API)"""
    
    model_config = ConfigDict(frozen=True) # Senior: La respuesta debe ser inmutable

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    # 4. COMPUTED FIELDS: Campos calculados que no existen en la DB
    # Pero que el Frontend necesita recibir.
    
    @computed_field
    @property
    def account_age_days(self) -> int:
        return (datetime.utcnow() - self.created_at).days
        
        


# --- Ejemplo de uso ---
try:
    # Datos que vienen de un JSON
    raw_data = {
        "email": "  user@example.com  ", # Se limpiará el espacio
        "username": "senior_dev",
        "password": "super_secret_password_123",
        "confirm_password": "super_secret_password_123"
    }
    
    
    # 1. Validamos entrada
    user_in = UserCreate(**raw_data)
    
    
    # 2. Simulamos guardado en DB y respuesta
    # .model_dump() ignorará 'confirm_password' por el exclude=True
    user_out = UserResponse(**user_in.model_dump(), id=uuid4())
    
    
    print(f"ID: {user_out.id}")
    print(f"Días de cuenta: {user_out.account_age_days}")
    print(f"JSON final: {user_out.model_dump_json()}")


except Exception as e:
    print(f"Error de validación: {e}")

```