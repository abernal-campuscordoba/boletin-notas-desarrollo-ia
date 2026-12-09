# Informe de la práctica

Nombre: ______________________   Fecha: ____________

## 1. Tests generados (CE a/c)
- Nº de tests creados: 37 (8 de `media`, 15 de `califica`, 14 de `buscar_alumno`).
- Resultado de `pytest -q`: **10 failed, 27 passed**.
- Tests que fallan sobre el código original: 10
  - `TestMedia.test_media_lista_vacia_lanza_value_error[lista_vacia]` → `ZeroDivisionError` en vez de `ValueError`.
  - `TestCalifica.test_calificacion_por_tramos[cinco]` y `[cinco_coma_cero]` → devuelve `"Insuficiente"` en vez de `"Suficiente"` con nota 5.
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[or_tautologico]`, `[or_simple]`, `[union_select]` y `[comentario_sql]` → la consulta devuelve todos los alumnos (o el alumno buscado) en vez de `[]`.
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[drop_table]` → `sqlite3.ProgrammingError: You can only execute one statement at a time`.
  - `TestBuscarAlumno.test_nombre_con_apostrofo_se_busca_como_texto[o_brien]` y `[d_angelo]` → `sqlite3.OperationalError: syntax error`.
- Casos límite que cubren: lista vacía, todo ceros/dieces y redondeo a 2 decimales en `media`; límites de los cinco tramos de `califica` (0, 4.99, 5, 5.0, 5.99, 6, 6.99, 7, 8.99, 9, 10); notas fuera de rango (-0.01, -1, 10.01, 11); búsqueda exacta, nombre vacío, nombres duplicados, búsqueda parcial, distinta caja y espacios inicial/final; inyección SQL (`OR 1=1`, `UNION SELECT`, comentario `--`, `DROP TABLE`); nombres con apóstrofo (`O'Brien`, `D'Angelo`).

## 2. Errores y vulnerabilidades encontrados (CE b)
| Nº | Dónde (archivo y función) | Qué pasa | Cómo lo detecté (test, revisión) | Corrección |
|----|---------------------------|----------|----------------------------------|------------|
| 1  | `notas.py` · `media()` (línea 10) | Con la lista vacía divide entre cero y lanza `ZeroDivisionError`; el README exige `ValueError`. | Test `test_media_lista_vacia_lanza_value_error[lista_vacia]` y revisión del código. | Validar antes de calcular: `if not notas: raise ValueError("La lista de notas está vacía")`. |
| 2  | `notas.py` · `califica()` (línea 28) | Usa `nota > 5`, por lo que `califica(5)` y `califica(5.0)` devuelven `"Insuficiente"` en vez de `"Suficiente"` (el tramo es 5–5.99). | Tests `test_calificacion_por_tramos[cinco]` y `[cinco_coma_cero]`. | Cambiar la condición a `if nota >= 5:`. |
| 3  | `notas.py` · `buscar_alumno()` (líneas 48–49) | El nombre se interpola en el SQL con un f-string: permite inyección SQL (tautologías, `UNION SELECT` y comentarios `--` devuelven filas; `DROP TABLE` lanza `ProgrammingError`), expone alumnos ajenos y rompe con apóstrofos (`O'Brien`). | Tests `test_inyeccion_sql_no_ejecuta_texto_del_usuario[...]` (5 payloads) y `test_nombre_con_apostrofo_se_busca_como_texto[...]` (2 nombres). | Parametrizar la consulta: `WHERE nombre = ?` y `con.execute(consulta, (nombre,))`. |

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
Comparo (modelos o prompts): A = ____________  B = ____________
| Criterio                  | A | B | Observaciones |
|---------------------------|---|---|---------------|
| Nº de tests               |   |   |               |
| ¿Pasan todos?             |   |   |               |
| Mutantes detectados (de 3)|   |   |               |
| Tiempo de revisión (min)  |   |   |               |

Conclusión (2-3 líneas): ____________________
