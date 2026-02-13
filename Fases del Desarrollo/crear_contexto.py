import os

# Archivos que QUEREMOS incluir (rutas relativas)
archivos_clave = [
    "1. Diseñar.md",
    "2. Configurar.md",
    "3. Construir.md",
    "4. Pulir.md",
    "5. Desplegar.md"

]

output_file = "contexto_proyecto.txt"

def crear_contexto():
    with open(output_file, "w", encoding="utf-8") as salida:
        salida.write("ESTE ES EL CÓDIGO ACTUAL DEL PROYECTO:\n")
        salida.write("========================================\n\n")
        
        for ruta in archivos_clave:
            if os.path.exists(ruta):
                salida.write(f"--- INICIO DE ARCHIVO: {ruta} ---\n")
                try:
                    with open(ruta, "r", encoding="utf-8") as entrada:
                        salida.write(entrada.read())
                except Exception as e:
                    salida.write(f"\n[Error leyendo archivo: {e}]\n")
                salida.write(f"\n--- FIN DE ARCHIVO: {ruta} ---\n\n")
            else:
                print(f"⚠️ No encontré: {ruta}")

    print(f"✅ ¡Listo! Archivo '{output_file}' creado.")
    print("Ahora arrastra ese archivo al chat de la IA.")

if __name__ == "__main__":
    crear_contexto()
