import sqlite3

# Conectamos a la base de datos ceoftar.db
conn = sqlite3.connect("ceoftar.db")
c = conn.cursor()

# Mostramos usuarios existentes
print("Usuarios actuales en la base de datos:")
for fila in c.execute("SELECT id, usuario, rol FROM usuarios"):
    # Evitar caracteres no ASCII en consola Windows
    try:
        print(fila)
    except Exception:
        print(str(fila))

# Actualizamos o creamos el usuario admin
try:
    c.execute("SELECT COUNT(*) FROM usuarios WHERE usuario='admin'")
    existe = c.fetchone()[0]

    if existe:
        c.execute("UPDATE usuarios SET contrasena='1234' WHERE usuario='admin'")
        conn.commit()
        print("OK: Contraseña del usuario 'admin' restablecida a '1234'")
    else:
        c.execute("INSERT INTO usuarios (usuario, contrasena, rol) VALUES ('admin', '1234', 'ADMIN')")
        conn.commit()
        print("OK: Usuario 'admin' creado con contraseña '1234'")
except Exception as e:
    # Evitar problemas de encoding en consola
    try:
        print("Error:", e)
    except Exception:
        print("Error al restablecer la contraseña del admin")

conn.close()
print("Listo. Probá iniciar sesión con: usuario 'admin' y contraseña '1234'")
