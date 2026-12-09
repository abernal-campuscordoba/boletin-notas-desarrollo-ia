"""Boletín de notas de Aria: cálculo de medias y calificaciones, y búsqueda en base de datos."""
import sqlite3


def media(notas):
    """Devuelve la media de una lista de notas, redondeada a 2 decimales.

    Si la lista está vacía lanza ValueError.
    """
    if not notas:
        raise ValueError("La lista de notas está vacía")
    return round(sum(notas) / len(notas), 2)


def califica(nota):
    """Convierte una nota (0-10) en su calificación.

    0 a 4.99 Insuficiente · 5 a 5.99 Suficiente · 6 a 6.99 Bien
    7 a 8.99 Notable · 9 a 10 Sobresaliente.
    Lanza ValueError si la nota está fuera de 0-10.
    """
    if nota < 0 or nota > 10:
        raise ValueError("La nota debe estar entre 0 y 10")
    if nota >= 9:
        return "Sobresaliente"
    if nota >= 7:
        return "Notable"
    if nota >= 6:
        return "Bien"
    if nota >= 5:
        return "Suficiente"
    return "Insuficiente"


def crear_bd():
    """Crea una base de datos SQLite en memoria con la tabla alumnos."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE alumnos(id INTEGER PRIMARY KEY, nombre TEXT, nota REAL)")
    return con


def anadir_alumno(con, nombre, nota):
    """Guarda un alumno con su nota."""
    con.execute("INSERT INTO alumnos(nombre, nota) VALUES (?, ?)", (nombre, nota))
    con.commit()


def buscar_alumno(con, nombre):
    """Devuelve las filas (id, nombre, nota) de los alumnos con ese nombre exacto."""
    consulta = "SELECT id, nombre, nota FROM alumnos WHERE nombre = ?"
    return con.execute(consulta, (nombre,)).fetchall()
