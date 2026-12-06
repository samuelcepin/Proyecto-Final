"""
Proyecto: Sistema de Gestion Financiera Personal
Modulo: Automatizacion de pruebas
Autor: Samuel Rafael Cepin Perez
Matricula: 2024-0566

Python se utiliza exclusivamente para compilar
y comprobar el funcionamiento del programa en C.
"""

import subprocess
import unittest
from pathlib import Path


# Rutas del proyecto
RAIZ = Path(__file__).resolve().parent.parent
BUILD = RAIZ / "build"

PROGRAMA = BUILD / "finanzas.exe"
PRUEBA_MODELO = BUILD / "prueba_modelo.exe"


def compilar(archivo, ejecutable):
    """Compila un archivo de lenguaje C mediante GCC."""

    subprocess.run(
        [
            "gcc",
            "-std=c11",
            "-Wall",
            "-Wextra",
            str(archivo),
            "-o",
            str(ejecutable)
        ],
        cwd=RAIZ,
        check=True,
        timeout=60
    )


def ejecutar(entradas):
    """Ejecuta el programa y devuelve su salida."""

    resultado = subprocess.run(
        [str(PROGRAMA)],
        input=entradas,
        capture_output=True,
        text=True,
        cwd=RAIZ,
        timeout=5,
        check=True
    )

    return resultado.stdout


class PruebasFinancieras(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Prepara y compila los programas antes de las pruebas."""

        BUILD.mkdir(exist_ok=True)

        compilar(
            RAIZ / "main.c",
            PROGRAMA
        )

        compilar(
            RAIZ / "pruebas" / "test_modelo.c",
            PRUEBA_MODELO
        )

    def test_menu_principal(self):
        salida = ejecutar("0\n")

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            salida
        )

    def test_opciones_validas(self):

        opciones = {
            "1": "Registro de ingresos.",
            "2": "Registro de gastos.",
            "3": "Reporte semanal.",
            "4": "Reporte mensual.",
            "5": "Estadisticas financieras.",
            "6": "Configuracion del limite mensual."
        }

        for opcion, mensaje in opciones.items():

            with self.subTest(opcion=opcion):
                salida = ejecutar(opcion + "\n0\n")
                self.assertIn(mensaje, salida)

    def test_opciones_invalidas(self):

        for opcion in ["7", "8", "9"]:

            with self.subTest(opcion=opcion):
                salida = ejecutar(opcion + "\n0\n")
                self.assertIn("Opcion invalida", salida)

    def test_entradas_invalidas(self):

        entradas = [
            "abc",
            "12",
            "1x",
            "-1",
            "",
            "9" * 40
        ]

        for entrada in entradas:

            with self.subTest(entrada=entrada):
                salida = ejecutar(entrada + "\n0\n")
                self.assertIn("Entrada invalida", salida)
                self.assertIn(
                    "Gracias por utilizar el sistema.",
                    salida
                )

    def test_salida_del_programa(self):
        salida = ejecutar("0\n")

        self.assertIn(
            "Gracias por utilizar el sistema.",
            salida
        )

    def test_fin_de_entrada(self):
        salida = ejecutar("")

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            salida
        )

    def test_estructuras_de_datos(self):

        resultado = subprocess.run(
            [str(PRUEBA_MODELO)],
            capture_output=True,
            text=True,
            cwd=RAIZ,
            timeout=5,
            check=True
        )

        self.assertIn(
            "Prueba de estructuras completada correctamente.",
            resultado.stdout
        )


if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)
