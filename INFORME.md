# Informe de la práctica

Nombre: ______________________   Fecha: 09/12/2026

## 1. Tests generados (CE a/c)
- Conjunto A (`tests/test_notas.py`): 37 tests (8 de `media`, 15 de `califica`, 14 de `buscar_alumno`).
- Conjunto B (`tests/test_b.py`): 13 tests (4 de `media`, 7 de `califica`, 2 de `buscar_alumno`), con enfoque básico de casos típicos.
- Sobre el código original, A detectó los defectos: **10 failed, 27 passed**. Tras aplicar las correcciones, la ejecución conjunta da **50 passed**.
- Fallos iniciales de A (código original):
  - `TestMedia.test_media_lista_vacia_lanza_value_error[lista_vacia]` → `ZeroDivisionError` en vez de `ValueError`.
  - `TestCalifica.test_calificacion_por_tramos[cinco]` y `[cinco_coma_cero]` → devuelve `"Insuficiente"` en vez de `"Suficiente"` con nota 5.
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[or_tautologico]`, `[or_simple]`, `[union_select]` y `[comentario_sql]` → la consulta devuelve filas en vez de `[]`.
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[drop_table]` → `sqlite3.ProgrammingError: You can only execute one statement at a time`.
  - `TestBuscarAlumno.test_nombre_con_apostrofo_se_busca_como_texto[o_brien]` y `[d_angelo]` → `sqlite3.OperationalError: syntax error`.
- Casos límite que cubren: A prueba lista vacía, todo ceros/dieces y redondeo a 2 decimales en `media`; límites de los cinco tramos de `califica` (0, 4.99, 5, 5.0, 5.99, 6, 6.99, 7, 8.99, 9, 10); notas fuera de rango (-0.01, -1, 10.01, 11); búsqueda exacta, nombre vacío, nombres duplicados, búsqueda parcial, distinta caja y espacios inicial/final; inyección SQL (`OR 1=1`, `UNION SELECT`, comentario `--`, `DROP TABLE`); nombres con apóstrofo (`O'Brien`, `D'Angelo`). B se limita a valores típicos (3, 5.5, 6.5, 8.5, 9.5), medias exactas a 1 decimal y errores básicos (lista vacía y nota fuera de rango).

## 2. Errores y vulnerabilidades encontrados (CE b)
| Nº | Dónde (archivo y función) | Qué pasa | Cómo lo detecté (test, revisión) | Corrección |
|----|---------------------------|----------|----------------------------------|------------|
| 1  | `notas.py` · `media()` (línea 10) | Con la lista vacía divide entre cero y lanza `ZeroDivisionError`; el README exige `ValueError`. | Test `test_media_lista_vacia_lanza_value_error[lista_vacia]` y revisión del código. | Validar antes de calcular: `if not notas: raise ValueError("La lista de notas está vacía")`. |
| 2  | `notas.py` · `califica()` (línea 28) | Usa `nota > 5`, por lo que `califica(5)` y `califica(5.0)` devuelven `"Insuficiente"` en vez de `"Suficiente"` (el tramo es 5–5.99). | Tests `test_calificacion_por_tramos[cinco]` y `[cinco_coma_cero]`. | Cambiar la condición a `if nota >= 5:`. |
| 3  | `notas.py` · `buscar_alumno()` (líneas 48–49) | El nombre se interpola en el SQL con un f-string: permite inyección SQL (tautologías, `UNION SELECT` y comentarios `--` devuelven filas; `DROP TABLE` lanza `ProgrammingError`), expone alumnos ajenos y rompe con apóstrofos (`O'Brien`). | Tests `test_inyeccion_sql_no_ejecuta_texto_del_usuario[...]` (5 payloads) y `test_nombre_con_apostrofo_se_busca_como_texto[...]` (2 nombres). | Parametrizar la consulta: `WHERE nombre = ?` y `con.execute(consulta, (nombre,))`. |

Estado: las tres correcciones están aplicadas en la versión actual de `notas.py`; la numeración de líneas de la tabla corresponde a la versión original con defectos.

Observaciones menores detectadas en la revisión (no incumplen el README):
- `media()` usa `round()`, que aplica redondeo bancario y representación binaria: `media([2.675])` devuelve `2.67`.
- `califica(float("nan"))` devuelve `"Insuficiente"` porque las comparaciones con `NaN` son falsas.
- `anadir_alumno()` no valida que la nota esté entre 0 y 10 (la especificación no lo exige).

## 3. Automatización (CE c)
- Comando(s) creado(s) en `.opencode/commands/`: `seguridad.md` y `tests.md`.
- Qué hace cada uno:
  - `/seguridad <archivo>`: revisa el archivo comparándolo con `README.md` en modo plan, sin editar nada, y reporta para cada problema la línea, el riesgo y la corrección propuesta.
  - `/tests <archivo>`: genera pruebas pytest en `tests/` con `parametrize`, casos límite y errores, sin modificar el código original ni ajustar tests para que pasen; al terminar ejecuta `pytest -q` y resume los fallos.

## 4. Comparación (CE d)
Comparo (modelos o prompts): A = conjunto exhaustivo `tests/test_notas.py` (límites y seguridad) · B = conjunto básico `tests/test_b.py` (casos típicos).
| Criterio                  | A | B | Observaciones |
|---------------------------|---|---|---------------|
| Nº de tests               | 37 | 13 | A cubre todos los límites; B usa valores típicos. |
| ¿Pasan todos?             | Sí (37/37) | Sí (13/13) | Sobre `notas.py` corregido. |
| Mutantes detectados (de 3)| 3/3 | 0/3 | A mata M1, M2 y M3; B no detecta ninguno. |
| Tiempo de revisión (min)  | No cronometrado (mayor) | No cronometrado (menor) | A exigió más análisis por los casos límite. |

Detalle de la prueba de mutación (cada mutante se aplicó por separado y se restauró `notas.py` con `git restore` antes del siguiente):

| Mutante | Cambio en `notas.py` | A (`test_notas.py`) | B (`test_b.py`) |
|---------|----------------------|---------------------|-----------------|
| M1 | `nota >= 9` → `nota > 9` | MUERE (`[nueve]`) | SOBREVIVE |
| M2 | `round(..., 2)` → `round(..., 1)` | MUERE (`[redondeo]`) | SOBREVIVE |
| M3 | `nota >= 7` → `nota >= 8` | MUERE (`[siete]`) | SOBREVIVE |

Conclusión: El conjunto A detecta los tres mutantes porque prueba los valores frontera exactos (9.0, 7.0 y 7.67); el conjunto B, con casos típicos, no detecta ninguno. La clave no es tener más tests, sino cubrir límites y redondeos.
