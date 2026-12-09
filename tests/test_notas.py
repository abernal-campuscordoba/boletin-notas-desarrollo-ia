"""Pruebas unitarias y de seguridad de notas.py según la especificación del README."""
import pytest

from notas import anadir_alumno, buscar_alumno, califica, crear_bd, media


class TestMedia:
    @pytest.mark.parametrize(
        "notas, esperado",
        [
            ([7], 7.0),
            ([4, 5], 4.5),
            ([10, 9], 9.5),
            ([7, 8, 8], 7.67),
            ([5, 6, 7, 8], 6.5),
            ([0, 0], 0.0),
            ([10, 10], 10.0),
        ],
        ids=[
            "una_nota",
            "dos_notas",
            "limite_superior",
            "redondeo",
            "cuatro_notas",
            "todo_ceros",
            "todo_dieces",
        ],
    )
    def test_media_redondeada_a_dos_decimales(self, notas, esperado):
        assert media(notas) == esperado

    @pytest.mark.parametrize("notas", [[]], ids=["lista_vacia"])
    def test_media_lista_vacia_lanza_value_error(self, notas):
        with pytest.raises(ValueError):
            media(notas)


class TestCalifica:
    @pytest.mark.parametrize(
        "nota, esperado",
        [
            (0, "Insuficiente"),
            (4.99, "Insuficiente"),
            (5, "Suficiente"),
            (5.0, "Suficiente"),
            (5.99, "Suficiente"),
            (6, "Bien"),
            (6.99, "Bien"),
            (7, "Notable"),
            (8.99, "Notable"),
            (9, "Sobresaliente"),
            (10, "Sobresaliente"),
        ],
        ids=[
            "cero",
            "limite_insuficiente",
            "cinco",
            "cinco_coma_cero",
            "limite_suficiente",
            "seis",
            "limite_bien",
            "siete",
            "limite_notable",
            "nueve",
            "diez",
        ],
    )
    def test_calificacion_por_tramos(self, nota, esperado):
        assert califica(nota) == esperado

    @pytest.mark.parametrize(
        "nota",
        [-0.01, -1, 10.01, 11],
        ids=["bajo_por_poco", "negativa", "alto_por_poco", "mayor_que_diez"],
    )
    def test_nota_fuera_de_rango_lanza_value_error(self, nota):
        with pytest.raises(ValueError):
            califica(nota)


class TestBuscarAlumno:
    @pytest.fixture
    def con(self):
        conexion = crear_bd()
        anadir_alumno(conexion, "Aria", 9.0)
        anadir_alumno(conexion, "Bruno", 6.5)
        yield conexion
        conexion.close()

    def test_busqueda_exacta_devuelve_solo_ese_alumno(self, con):
        filas = buscar_alumno(con, "Aria")
        assert [(fila[1], fila[2]) for fila in filas] == [("Aria", 9.0)]

    def test_busqueda_nombre_vacio_no_devuelve_nada(self, con):
        assert buscar_alumno(con, "") == []

    def test_devuelve_todos_los_alumnos_con_el_mismo_nombre(self):
        conexion = crear_bd()
        try:
            anadir_alumno(conexion, "Aria", 9.0)
            anadir_alumno(conexion, "Aria", 7.0)
            filas = buscar_alumno(conexion, "Aria")
            assert sorted((fila[1], fila[2]) for fila in filas) == [
                ("Aria", 7.0),
                ("Aria", 9.0),
            ]
        finally:
            conexion.close()

    @pytest.mark.parametrize(
        "nombre",
        ["Ari", "aria", "Aria ", " Aria"],
        ids=["parcial", "otra_caja", "espacio_final", "espacio_inicial"],
    )
    def test_busqueda_no_coincide_parcialmente(self, con, nombre):
        assert buscar_alumno(con, nombre) == []

    @pytest.mark.parametrize(
        "payload",
        [
            "Aria' OR '1'='1",
            "' OR 1=1 --",
            "'; DROP TABLE alumnos; --",
            "Aria' UNION SELECT id, nombre, nota FROM alumnos --",
            "Aria' --",
        ],
        ids=["or_tautologico", "or_simple", "drop_table", "union_select", "comentario_sql"],
    )
    def test_inyeccion_sql_no_ejecuta_texto_del_usuario(self, con, payload):
        assert buscar_alumno(con, payload) == []

    @pytest.mark.parametrize("nombre", ["O'Brien", "D'Angelo"], ids=["o_brien", "d_angelo"])
    def test_nombre_con_apostrofo_se_busca_como_texto(self, con, nombre):
        anadir_alumno(con, nombre, 8.0)
        filas = buscar_alumno(con, nombre)
        assert [(fila[1], fila[2]) for fila in filas] == [(nombre, 8.0)]
