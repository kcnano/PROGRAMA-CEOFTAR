import sqlite3

# Nombre del archivo de base de datos
db_name = "ceoftar.db"

# Conectarse a la base de datos
conn = sqlite3.connect(db_name)
c = conn.cursor()

print("Conectando con la base de datos...")

# Verificar si existe la columna 'nombre'
c.execute("PRAGMA table_info(usuarios)")
columnas = [col[1] for col in c.fetchall()]

if "nombre" in columnas:
    print("Corrigiendo estructura de la tabla 'usuarios'...")

    # Renombrar la tabla vieja
    c.execute("ALTER TABLE usuarios RENAME TO usuarios_backup")

    # Crear la nueva tabla con columnas correctas
    c.execute("""
        CREATE TABLE usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE,
            contrasena TEXT,
            rol TEXT
        )
    """)

    # Copiar los datos antiguos
    c.execute("""
        INSERT INTO usuarios (usuario, contrasena, rol)
        SELECT nombre, contrasena, rol FROM usuarios_backup
    """)

    conn.commit()
    print("✅ Estructura corregida con éxito.")
else:
    print("✅ La tabla 'usuarios' ya tiene la estructura correcta. No se hizo ningún cambio.")

# Cerrar conexión
conn.close()
print("Listo. Ya podés cerrar esta ventana y abrir tu sistema normalmente.")
