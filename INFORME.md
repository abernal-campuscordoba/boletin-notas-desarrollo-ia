# Informe de la práctica

Nombre: ______________________   Fecha: ____________

## 1. Tests generados (CE a/c)
- Nº de tests creados: 29 (6 de `media`, 14 de `califica`, 9 de `buscar_alumno`)
- Tests que fallan sobre el código original: 7
  - `TestMedia.test_media_lista_vacia_lanza_value_error[lista_vacia]`
  - `TestCalifica.test_calificacion_por_tramos[cinco]`
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[or_tautologico]`
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[or_simple]`
  - `TestBuscarAlumno.test_inyeccion_sql_no_ejecuta_texto_del_usuario[drop_table]`
  - `TestBuscarAlumno.test_nombre_con_apostrofo_se_busca_como_texto[o_brien]`
  - `TestBuscarAlumno.test_nombre_con_apostrofo_se_busca_como_texto[d_angelo]`
- Casos límite que cubren: lista vacía y redondeo a 2 decimales en `media`; tramos y límites de `califica` (0, 4.99, 5, 5.99, 6, 6.99, 7, 8.99, 9, 10); notas fuera de rango (-0.01, -1, 10.01, 11); búsqueda exacta frente a parcial, mayúsculas y espacios; inyección SQL (`OR 1=1`, `DROP TABLE`); nombres con apóstrofo (`O'Brien`, `D'Angelo`).

## 2. Errores y vulnerabilidades encontrados (CE b)
| Nº | Dónde (archivo y función) | Qué pasa | Cómo lo detecté (test, revisión) | Corrección |
|----|---------------------------|----------|----------------------------------|------------|
| 1  | `notas.py` · `media()` (línea 10) | Con la lista vacía divide entre cero y lanza `ZeroDivisionError`; el README exige `ValueError`. | Test `test_media_lista_vacia_lanza_value_error[lista_vacia]` y revisión del código. | Validar antes de calcular: `if not notas: raise ValueError("La lista de notas está vacía")`. |
| 2  | `notas.py` · `califica()` (línea 28) | Usa `nota > 5`, por lo que `califica(5)` devuelve `"Insuficiente"` en vez de `"Suficiente"` (el tramo es 5–5.99). | Test `test_calificacion_por_tramos[cinco]`. | Cambiar la condición a `if nota >= 5:`. |
| 3  | `notas.py` · `buscar_alumno()` (líneas 48–49) | El nombre se interpola en el SQL con un f-string: permite inyección SQL (`' OR '1'='1` devuelve todos los alumnos) y rompe con apóstrofos (`O'Brien`). | Tests `test_inyeccion_sql_no_ejecuta_texto_del_usuario[...]` y `test_nombre_con_apostrofo_se_busca_como_texto[...]`. | Parametrizar la consulta: `WHERE nombre = ?` y `con.execute(consulta, (nombre,))`. |

## 3. Automatización (CE c)
- Comando(s) creado(s) en `.opencode/commands/`: ____________________
- Qué hace cada uno: ____________________

## 4. Comparación (CE d)
Comparo (modelos o prompts): A = ____________  B = ____________
| Criterio                  | A | B | Observaciones |
|---------------------------|---|---|---------------|
| Nº de tests               |   |   |               |
| ¿Pasan todos?             |   |   |               |
| Mutantes detectados (de 3)|   |   |               |
| Tiempo de revisión (min)  |   |   |               |

Conclusión (2-3 líneas): ____________________
