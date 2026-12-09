# Boletín de notas · Aria

Mini-proyecto en Python para la práctica de pruebas automáticas con IA.
Archivo principal: `notas.py` (medias, calificaciones y búsqueda de alumnos en SQLite).

## Lo que debe hacer (especificación)

- `media(notas)`: media redondeada a 2 decimales. Si la lista está vacía, lanza `ValueError`.
- `califica(nota)`: 0 a 4.99 Insuficiente · 5 a 5.99 Suficiente · 6 a 6.99 Bien · 7 a 8.99 Notable · 9 a 10 Sobresaliente. Fuera de 0-10, lanza `ValueError`.
- `buscar_alumno(con, nombre)`: devuelve los alumnos con ese nombre exacto, y nunca ejecuta texto del usuario como SQL.

## Cómo se ejecuta

    pip install pytest
    pytest -q
