"""Conjunto B: pruebas básicas de aceptación (enfoque vago).

Alternativa al conjunto A: comprueba casos típicos de uso, sin recorrer
todos los límites de los tramos ni casos de redondeo problemáticos.
"""
import pytest

from notas import anadir_alumno, buscar_alumno, califica, crear_bd, media


class TestMediaBasica:
    @pytest.mark.parametrize(
        ("notas", "esperado"),
        [
            ([4, 5], 4.5),
            ([5, 6, 7], 6.0),
            ([10, 9], 9.5),
        ],
        ids=["dos_notas", "tres_notas", "notas_altas"],
    )
    def test_media_de_notas_tipicas(self, notas, esperado):
        assert media(notas) == esperado

    def test_media_lista_vacia(self):
        with pytest.raises(ValueError):
            media([])


class TestCalificaBasica:
    @pytest.mark.parametrize(
        ("nota", "esperado"),
        [
            (3, "Insuficiente"),
            (5.5, "Suficiente"),
            (6.5, "Bien"),
            (8.5, "Notable"),
            (9.5, "Sobresaliente"),
        ],
        ids=["suspenso", "suficiente", "bien", "notable", "sobresaliente"],
    )
    def test_califica_valores_tipicos(self, nota, esperado):
        assert califica(nota) == esperado

    @pytest.mark.parametrize("nota", [-1, 11], ids=["negativa", "mayor_que_diez"])
    def test_califica_fuera_de_rango(self, nota):
        with pytest.raises(ValueError):
            califica(nota)


class TestBusquedaBasica:
    @pytest.fixture
    def con(self):
        conexion = crear_bd()
        anadir_alumno(conexion, "Aria", 9.0)
        anadir_alumno(conexion, "Bruno", 6.5)
        yield conexion
        conexion.close()

    def test_busca_alumno_existente(self, con):
        filas = buscar_alumno(con, "Aria")
        assert len(filas) == 1
        assert filas[0][1] == "Aria"

    def test_busca_alumno_inexistente(self, con):
        assert buscar_alumno(con, "Carlos") == []
