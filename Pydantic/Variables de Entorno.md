```Cargar variables de entorno desde  Pydantic en lugar de python-dotenv por seguridad, ya que pydantic valida los tipos de datos automáticamente, también si falta una variable lanzará un error automáticamente evitando errores silenciosos durante ejecución.```


#pydantic


Instalar:
	`pip install pydantic-settings`



### Código Base:

```
from pydantic import Field
from pydantic-setting import BaseSettings, SettingConfigDict

class Settings(BaseSettings):
	
	# Variables con tipos definidos
	
	
    timeout: int = Field(
        default=30,
        validation_alias="API_TIMEOUT",
        ge=1,
        le=60,
        description="Tiempo de espera en segundos para la API"
    )
    
    
	secret_key: str = Field(pattern=r"^sk_")


	
	
	
	# Configuración para leer desde un archivo .env 
	
	model_config = SettingConfigDict(env_file='.env', env_file_encoding='utf-8')
	
	
# Al instanciar, Pydantic busca en el sistema y luego en el .env

settings = Settings()
print(settings.puertos) # Ya es un entero (int)


```



## Parámetros que toma Field() para BaseSettings


- **`alias`**: Nombre alternativo para la variable. Se usa tanto para validación como para serialización.

- **`validation_alias`**: El nombre exacto que Pydantic debe buscar en tu archivo `.env` o variables de sistema. Es ideal si tu `.env` usa mayúsculas (ej: `DB_PORT`) pero tu código usa minúsculas (`db_port`)

- **`serialization_alias`**: El nombre que se usará cuando conviertas el objeto a un diccionario o JSON.

- **`default`**: El valor que se usará si la variable no existe en el entorno.

- **`default_factory`**: Una función que se ejecuta para generar el valor (ej: `default_factory=datetime.now`).


#### Validaciones numéricas (`int`, `float`)

- **`gt`** (Greater than): Mayor que.
- **`ge`** (Greater or equal): Mayor o igual que.
- **`lt`** (Less than): Menor que.
- **`le`** (Less or equal): Menor o igual que.
- **`multiple_of`**: El número debe ser múltiplo de X.

#### Validaciones de Texto

- **`min_length`**: Longitud mínima de la cadena.
- **`max_length`**: Longitud máxima.
- **`pattern`**: Una expresión regular (regex) que el texto debe cumplir obligatoriamente.


#### Documentación y UI

- **`description`**: Un texto explicando qué hace la variable. Útil si generas documentación automática con la documentación de Pydantic.
- **`title`**: Un nombre legible para humanos.
- **`examples`**: Una lista de ejemplos de valores válidos.


#### Control de visibilidad y acceso

- **`exclude`**: Si es `True`, esta variable no se incluirá cuando exportes la configuración (ej. `settings.model_dump()`).
- **`frozen`**: Si es `True`, el valor no se puede cambiar después de cargar la configuración (la hace de "solo lectura").