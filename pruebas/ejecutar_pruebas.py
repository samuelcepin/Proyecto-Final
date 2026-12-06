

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

        BUILD.mkdir(exist_ok=True)

        # Compilar el programa principal
        compilar(
            RAIZ / "main.c",
            PROGRAMA,
            RAIZ / "movimientos.c",
            RAIZ / "validaciones.c"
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

    # PRUEBAS DEL MENU PRINCIPAL

    def test_menu_principal(self):

        salida = ejecutar("0\n")

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            salida
        )

    def test_opciones_validas(self):

        opciones = {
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

    # PRUEBAS DE ESTRUCTURAS Y VALIDACIONES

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

    # PRUEBAS DEL REGISTRO DE INGRESOS

    def test_registrar_ingreso(self):

        entrada = (
            "1\n"
            "05/12/2026\n"
            "Salario\n"
            "25000.50\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertIn(
            "Ingreso registrado correctamente.",
            salida
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("Fecha: 05/12/2026", salida)
        self.assertIn("Descripcion: Salario", salida)
        self.assertIn("Monto: RD$ 25000.50", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_ingreso_datos_invalidos(self):

        entrada = (
            "1\n"
            "31/02/2026\n"
            "29/02/2026\n"
            "05/12/2026\n"
            "\n"
            "   \n"
            + "a" * 300 + "\n"
            "Trabajo adicional\n"
            "-100\n"
            "0\n"
            "12.345\n"
            "1500,75\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 2)

        self.assertEqual(
            salida.count("Descripcion invalida"), 3
        )

        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            1
        )

        self.assertIn("Monto: RD$ 1500.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_ingresos(self):

        entrada = (
            "1\n"
            "01/12/2026\n"
            "Salario\n"
            "25000\n"
            "1\n"
            "05/12/2026\n"
            "Trabajo adicional\n"
            "1500.25\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("Monto: RD$ 25000.00", salida)
        self.assertIn("Monto: RD$ 1500.25", salida)
        self.assertIn("Movimientos registrados: 2\n", salida)

    def test_ingreso_incompleto(self):

        entrada = (
            "1\n"
            "05/12/2026\n"
            "Salario\n"
        )

        salida = ejecutar(entrada)

        self.assertNotIn(
            "Ingreso registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    # PRUEBAS DEL REGISTRO DE GASTOS

    def test_registrar_gasto(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra de alimentos\n"
            "Alimentacion\n"
            "1500.50\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertIn(
            "Gasto registrado correctamente.",
            salida
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("Fecha: 05/12/2026", salida)
        self.assertIn("Descripcion: Compra de alimentos", salida)
        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Monto: RD$ 1500.50", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_gasto_datos_invalidos(self):

        entrada = (
            "2\n"
            "31/02/2026\n"
            "05/12/2026\n"
            "\n"
            "Compra\n"
            "\n"
            "   \n"
            + "a" * 40 + "\n"
            + "b" * 300 + "\n"
            "Alimentacion\n"
            "0\n"
            "-50\n"
            "12.345\n"
            "250,75\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 1)

        self.assertEqual(
            salida.count("Descripcion invalida"), 1
        )

        self.assertEqual(
            salida.count("Categoria invalida"), 4
        )

        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Monto: RD$ 250.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_gastos(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
            "500\n"
            "2\n"
            "06/12/2026\n"
            "Pasaje\n"
            "Transporte\n"
            "100\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            2
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Categoria: Transporte", salida)
        self.assertIn("Monto: RD$ 500.00", salida)
        self.assertIn("Monto: RD$ 100.00", salida)
        self.assertIn("Movimientos registrados: 2\n", salida)

    def test_gasto_incompleto(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
        )

        salida = ejecutar(entrada)

        self.assertNotIn(
            "Gasto registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    # PRUEBA DE INGRESOS Y GASTOS COMBINADOS

    def test_movimientos_combinados(self):

        entrada = (
            "1\n"
            "01/12/2026\n"
            "Salario\n"
            "25000\n"
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
            "500\n"
            "1\n"
            "06/12/2026\n"
            "Trabajo adicional\n"
            "1000\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("ID: 3\n", salida)
        self.assertIn("Movimientos registrados: 3\n", salida)


if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)
