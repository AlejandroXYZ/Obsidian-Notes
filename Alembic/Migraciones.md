

1. Ejecutar:
		```docker-compose exec backend alembic init alembic```


2. Abrir ```alembic/env.py```


3. Forzar a python a leer desde la raíz:

```sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))```


4. Importar archivos de los modelos ```models/user.py``` y la clase Base ```db/base.py```

5.  Reemplazar ```target_metadata = None``` por ```target_metadata=Base.metadata

6. Leer la URL desde la variable de entorno

```
db_url = os.getenv("DATABASE_URL", "postgresql://postgres:tu_password@db:5432/tu_banco")

if not db_url: raise ValueError("🚨 ERROR FATAL: No se encontró DATABASE_URL en el entorno.") 

```


6. Sobrescribimos la URL en tiempo de ejecución 
``` config.set_main_option("sqlalchemy.url", db_url)```


7. Generar la migración: Alembic leerá los modelos de Python, mirará la base de datos (que está vacía) y escribirá el SQL necesario para crear todo.


	```docker-compose exec api alembic revision --autogenerate -m "Creacion inicial de base de datos"```



8. Aplicar la migración(Construir tablas)

	`docker-compose exec api alembic upgrade head`

9. Agregar este comando al archivo docker-compose para que se creen las tablas automáticamente:

	`command: bash -c "alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"`

