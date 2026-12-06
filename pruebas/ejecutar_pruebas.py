import subprocess
import unittest
from pathlib import Path


# Rutas del proyecto
RAIZ = Path(__file__).resolve().parent.parent
BUILD = RAIZ / "build"

PROGRAMA = BUILD / "finanzas.exe"
PRUEBA_MODELO = BUILD / "prueba_modelo.exe"
PRUEBA_VALIDACIONES = BUILD / "prueba_validaciones.exe"


def compilar(archivo, ejecutable, *archivos_adicionales):
    """Compila uno o varios archivos C mediante GCC."""

    subprocess.run(
        [
            "gcc",
            "-std=c11",
            "-Wall",
            "-Wextra",
            str(archivo),
            *[str(a) for a in archivos_adicionales],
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

        # Compilar el programa principal
        compilar(
            RAIZ / "main.c",
            PROGRAMA
        )

        # Compilar la prueba de estructuras
        compilar(
            RAIZ / "pruebas" / "test_modelo.c",
            PRUEBA_MODELO
        )

        # Compilar la prueba de validaciones
        compilar(
            RAIZ / "pruebas" / "test_validaciones.c",
            PRUEBA_VALIDACIONES,
            RAIZ / "validaciones.c"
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

                self.assertIn(
                    "Entrada invalida",
                    salida
                )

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

    def test_validaciones(self):

        resultado = subprocess.run(
            [str(PRUEBA_VALIDACIONES)],
            capture_output=True,
            text=True,
            cwd=RAIZ,
            timeout=5,
            check=True
        )

        self.assertIn(
            "Pruebas de validaciones completadas correctamente.",
            resultado.stdout
        )


if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)
