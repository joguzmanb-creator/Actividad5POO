"""
Agenda de Contactos - Aplicación CRUD con interfaz gráfica y archivo de texto
Programación Orientada a Objetos - Actividad 5

Guarda los contactos en 'contactos.txt', un registro por línea con el
formato  Nombre!Numero  (mismo delimitador de la guía de GeeksforGeeks).

Estructura (POO):
    - Contacto         : entidad del dominio (nombre, número)
    - GestorContactos  : capa de acceso al archivo (create, read, update, delete)
    - AppContactos     : interfaz gráfica (formulario + botones + tabla)

Ejecutar:  python agenda_contactos.py
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox


# ==========================================================================
#  MODELO  (entidad del dominio)
# ==========================================================================
class Contacto:
    """Representa un contacto de la agenda."""

    SEP = "!"  # delimitador usado dentro del archivo

    def __init__(self, nombre: str, numero: str):
        self.nombre = nombre.strip()
        self.numero = numero.strip()

    def to_linea(self) -> str:
        """Convierte el contacto a la línea de texto que se guarda en el archivo."""
        return f"{self.nombre}{self.SEP}{self.numero}"

    @staticmethod
    def from_linea(linea: str) -> "Contacto":
        """Crea un Contacto a partir de una línea leída del archivo."""
        nombre, numero = linea.strip().split(Contacto.SEP, 1)
        return Contacto(nombre, numero)

    def __str__(self) -> str:
        return f"{self.nombre} - {self.numero}"


# ==========================================================================
#  ACCESO A DATOS  (toda la lectura/escritura del archivo vive aquí)
# ==========================================================================
class GestorContactos:
    """Encapsula las operaciones CRUD sobre el archivo de contactos."""

    def __init__(self, ruta: str = "contactos.txt"):
        self.ruta = ruta
        # Si el archivo no existe todavía, lo creamos vacío.
        if not os.path.exists(self.ruta):
            open(self.ruta, "w", encoding="utf-8").close()

    # -- CREATE ------------------------------------------------------------
    def crear(self, contacto: Contacto) -> None:
        """Agrega un contacto nuevo. Lanza ValueError si el nombre ya existe."""
        if self.buscar(contacto.nombre) is not None:
            raise ValueError(f"Ya existe un contacto llamado '{contacto.nombre}'.")
        with open(self.ruta, "a", encoding="utf-8") as f:
            f.write(contacto.to_linea() + "\n")

    # -- READ --------------------------------------------------------------
    def leer_todos(self) -> list:
        """Devuelve la lista de todos los contactos del archivo."""
        contactos = []
        with open(self.ruta, "r", encoding="utf-8") as f:
            for linea in f:
                if linea.strip():                 # ignora líneas en blanco
                    contactos.append(Contacto.from_linea(linea))
        return contactos

    def buscar(self, nombre: str):
        """Devuelve el Contacto con ese nombre (sin importar mayúsculas), o None."""
        objetivo = nombre.strip().lower()
        for c in self.leer_todos():
            if c.nombre.lower() == objetivo:
                return c
        return None

    # -- UPDATE ------------------------------------------------------------
    def actualizar(self, nombre: str, nuevo_numero: str) -> bool:
        """Cambia el número del contacto indicado. True si lo encontró."""
        contactos = self.leer_todos()
        encontrado = False
        for c in contactos:
            if c.nombre.lower() == nombre.strip().lower():
                c.numero = nuevo_numero.strip()
                encontrado = True
        if encontrado:
            self._guardar_todos(contactos)
        return encontrado

    # -- DELETE ------------------------------------------------------------
    def eliminar(self, nombre: str) -> bool:
        """Elimina el contacto indicado. True si lo encontró."""
        contactos = self.leer_todos()
        restantes = [c for c in contactos if c.nombre.lower() != nombre.strip().lower()]
        if len(restantes) == len(contactos):
            return False                          # no se encontró nada que borrar
        self._guardar_todos(restantes)
        return True

    # -- auxiliar ----------------------------------------------------------
    def _guardar_todos(self, contactos: list) -> None:
        """Reescribe el archivo completo a partir de una lista de contactos."""
        with open(self.ruta, "w", encoding="utf-8") as f:
            for c in contactos:
                f.write(c.to_linea() + "\n")


# ==========================================================================
#  INTERFAZ GRÁFICA  (formulario + botones CRUD + tabla)
# ==========================================================================
class AppContactos(tk.Tk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()
        self.gestor = GestorContactos()
        self.title("Agenda de Contactos - CRUD")
        self.geometry("580x500")
        self.resizable(False, False)
        self._construir_ui()
        self.listar()            # carga los contactos al abrir

    # -- construcción de los widgets --------------------------------------
    def _construir_ui(self):
        # ---- Formulario ----
        form = ttk.LabelFrame(self, text="Datos del contacto")
        form.pack(fill="x", padx=12, pady=(12, 6))

        ttk.Label(form, text="Nombre:").grid(row=0, column=0, sticky="w", padx=8, pady=6)
        self.entry_nombre = ttk.Entry(form, width=40)
        self.entry_nombre.grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(form, text="Número:").grid(row=1, column=0, sticky="w", padx=8, pady=6)
        self.entry_numero = ttk.Entry(form, width=40)
        self.entry_numero.grid(row=1, column=1, padx=8, pady=6)

        # ---- Botones CRUD ----
        botones = ttk.Frame(self)
        botones.pack(fill="x", padx=12, pady=6)
        ttk.Button(botones, text="Create", command=self.crear).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(botones, text="Read",   command=self.listar).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(botones, text="Update", command=self.actualizar).pack(side="left", expand=True, fill="x", padx=3)
        ttk.Button(botones, text="Delete", command=self.eliminar).pack(side="left", expand=True, fill="x", padx=3)

        # ---- Tabla de contactos ----
        marco_tabla = ttk.LabelFrame(self, text="Contactos guardados")
        marco_tabla.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        self.tabla = ttk.Treeview(marco_tabla, columns=("nombre", "numero"),
                                  show="headings", height=10)
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("numero", text="Número")
        self.tabla.column("nombre", width=300)
        self.tabla.column("numero", width=220)
        self.tabla.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        # Al seleccionar una fila, sus datos pasan al formulario
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar_fila)

    # -- operaciones CRUD (cada botón llama a una de estas) ---------------
    def crear(self):
        nombre, numero = self._leer_form()
        if not self._validar(nombre, numero):
            return
        try:
            self.gestor.crear(Contacto(nombre, numero))
            messagebox.showinfo("Create", f"Contacto '{nombre}' agregado.")
            self._limpiar()
            self.listar()
        except ValueError as e:
            messagebox.showwarning("Create", str(e))

    def listar(self):
        # vacía la tabla y la vuelve a llenar desde el archivo
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for c in self.gestor.leer_todos():
            self.tabla.insert("", "end", values=(c.nombre, c.numero))

    def actualizar(self):
        nombre, numero = self._leer_form()
        if not self._validar(nombre, numero):
            return
        if self.gestor.actualizar(nombre, numero):
            messagebox.showinfo("Update", f"Contacto '{nombre}' actualizado.")
            self._limpiar()
            self.listar()
        else:
            messagebox.showwarning("Update", f"No existe un contacto llamado '{nombre}'.")

    def eliminar(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Delete", "Escribe el nombre del contacto a eliminar.")
            return
        if not messagebox.askyesno("Delete", f"¿Eliminar el contacto '{nombre}'?"):
            return
        if self.gestor.eliminar(nombre):
            messagebox.showinfo("Delete", f"Contacto '{nombre}' eliminado.")
            self._limpiar()
            self.listar()
        else:
            messagebox.showwarning("Delete", f"No existe un contacto llamado '{nombre}'.")

    # -- utilidades de la interfaz ----------------------------------------
    def _leer_form(self):
        return self.entry_nombre.get().strip(), self.entry_numero.get().strip()

    def _seleccionar_fila(self, _evento):
        seleccion = self.tabla.selection()
        if seleccion:
            nombre, numero = self.tabla.item(seleccion[0], "values")
            self._limpiar()
            self.entry_nombre.insert(0, nombre)
            self.entry_numero.insert(0, numero)

    def _validar(self, nombre, numero):
        if not nombre or not numero:
            messagebox.showwarning("Datos incompletos", "Debes llenar nombre y número.")
            return False
        if not numero.isdigit():
            messagebox.showwarning("Número inválido", "El número solo debe contener dígitos.")
            return False
        return True

    def _limpiar(self):
        self.entry_nombre.delete(0, "end")
        self.entry_numero.delete(0, "end")


# ==========================================================================
if __name__ == "__main__":
    AppContactos().mainloop()
