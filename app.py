# -*- coding: utf-8 -*-
import logging
import tkinter as tk
from tkinter import PhotoImage, messagebox
from modulos.login import verificar_login
from modulos.recepcion import mostrar_recepcion
from modulos.consultorio import mostrar_consultorio
# Usar el módulo original de agenda (consolidado)
from modulos.agendados import mostrar_agenda
from modulos.seguridad import obtener_rol_usuario, mostrar_gestion_usuarios
try:
    from modulos.estadisticas import mostrar_estadisticas
except Exception:
    mostrar_estadisticas = None
from modulos.ui import apply_theme, COLORS
from modulos.db import ensure_schema

# Logging básico: archivo único en el directorio del proyecto
logging.basicConfig(
    filename="ceoftar.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("ceoftar")


# =========================================================
# CIERRE GLOBAL
# =========================================================
def cerrar_todo():
    try:
        root = tk._default_root
        if root:
            root.destroy()
    except Exception:
        pass


# =========================================================
# MENU PRINCIPAL (Toplevel)
# =========================================================
def abrir_menu_principal(usuario):
    menu = tk.Toplevel()  # Toplevel (NO Tk)
    menu.title(f"CEOFTAR - Sistema de Historias Clinicas ({usuario})")
    try:
        menu.state("zoomed")
    except Exception:
        pass
    menu.configure(bg="white")
    menu.protocol("WM_DELETE_WINDOW", cerrar_todo)

    # ---------- Contenedor con scroll ----------
    cont = tk.Frame(menu, bg="white")
    cont.pack(fill="both", expand=True)

    canvas = tk.Canvas(cont, bg="white", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)

    sb = tk.Scrollbar(cont, orient="vertical", command=canvas.yview)
    sb.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=sb.set)

    def _on_wheel(e):
        canvas.yview_scroll(int(-1*(e.delta/120)), "units")
    canvas.bind_all("<MouseWheel>", _on_wheel)

    body = tk.Frame(canvas, bg="white")
    win = canvas.create_window((0, 0), window=body, anchor="n")

    def ajustar(e):
        canvas.configure(scrollregion=canvas.bbox("all"))
        w = e.width
        ancho = 520
        x = (w - ancho) // 2
        canvas.coords(win, x, 0)
        canvas.itemconfig(win, width=ancho)
    canvas.bind("<Configure>", ajustar)

    # ---------- Logo / titulo ----------
    try:
        logo = PhotoImage(file="logo_ceoftar.png")
        logo = logo.subsample(3, 3)
        tk.Label(body, image=logo, bg="white").pack(pady=20)
        menu.__logo = logo
    except Exception:
        tk.Label(body, text="CEOFTAR", fg=COLORS["primary"], bg="white",
                 font=("Arial", 28, "bold")).pack(pady=20)

    tk.Label(body,
             text="Sistema de Historias Clinicas Oftalmologicas",
             bg="white", fg=COLORS["muted"], font=("Arial", 14, "italic")
             ).pack(pady=(0, 30))

    # ---------- Helper para abrir modulos con seguridad ----------
    def abrir_modulo(fn):
        """
        Abre el modulo como ventana hija (Toplevel) y espera a que cierre.
        Si hay error, lo muestra y el menu continua activo.
        """
        try:
            # Todos los modulos deben tener firma (parent, usuario)
            fn(menu, usuario)
        except Exception:
            import traceback, sys
            tb = traceback.format_exc()
            # registrar la traza en el log y mostrar mensaje amigable
            try:
                logger.exception("Error al abrir modulo: %s", getattr(fn, "__name__", str(fn)))
            except Exception:
                pass
            try:
                messagebox.showerror("Error", "Ocurrió un problema al abrir la ventana. Revise 'ceoftar.log' para más detalles.")
            except Exception:
                print(tb, file=sys.stderr)

    # ---------- Botones ----------
    rol = obtener_rol_usuario(usuario)

    botones = [
        ("Registro", COLORS["accent"], lambda: abrir_modulo(mostrar_recepcion)),
        ("Agenda de Pacientes",  COLORS["secondary"], lambda: abrir_modulo(mostrar_agenda)),
        ("Consultorio",          COLORS["ok"], lambda: abrir_modulo(mostrar_consultorio)),
    ]
    if rol == "ADMIN":
        botones.append(("Gestion de Usuarios", "#6C757D", lambda: abrir_modulo(mostrar_gestion_usuarios)))
        if mostrar_estadisticas:
            botones.append(("Estadísticas", COLORS["secondary"], lambda: abrir_modulo(mostrar_estadisticas)))
    botones.append(("Cerrar Programa", COLORS["danger"], cerrar_todo))

    for texto, color, cmd in botones:
        tk.Button(
            body, text=texto, command=cmd,
            bg=color, fg="white", bd=3, cursor="hand2",
            font=("Arial", 14, "bold"), width=30, height=2,
            activebackground=color
        ).pack(pady=10)


# =========================================================
# ARRANQUE
# =========================================================
if __name__ == "__main__":
    # Raiz unica y oculta
    root = tk.Tk()
    root.withdraw()
    # aplicar tema global
    try:
        apply_theme(root)
    except Exception:
        pass
    # asegurar esquema y datos base
    try:
        ensure_schema()
    except Exception:
        pass
    try:
        # El login debe llamar a abrir_menu_principal(usuario) al validar
        verificar_login(abrir_menu_principal)
        root.mainloop()  # unico mainloop de toda la app
    except Exception as e:
        try:
            logger.exception("Fallo al iniciar la aplicación")
        except Exception:
            pass
        try:
            messagebox.showerror("Error", "No se pudo iniciar el sistema. Revise 'ceoftar.log' para más detalles.")
        except Exception:
            pass
