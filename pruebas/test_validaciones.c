#include <stdio.h>
#include <assert.h>
#include "../src/validaciones.h"

int main(void)
{
    Fecha fecha = {0};
    long long monto = 0;

    // Pruebas de anios bisiestos
    assert(esBisiesto(2024));
    assert(!esBisiesto(2026));
    assert(!esBisiesto(1900));
    assert(esBisiesto(2000));

    // Pruebas de dias del mes
    assert(diasDelMes(2, 2024) == 29);
    assert(diasDelMes(2, 2026) == 28);
    assert(diasDelMes(13, 2026) == 0);

    // Pruebas de fechas
    assert(convertirFecha("29/02/2024", &fecha));

    assert(fecha.dia == 29 &&
           fecha.mes == 2 &&
           fecha.anio == 2024);

    assert(!convertirFecha("29/02/2026", &fecha));
    assert(!convertirFecha("31/04/2026", &fecha));
    assert(!convertirFecha("00/12/2026", &fecha));
    assert(!convertirFecha("01/13/2026", &fecha));
    assert(!convertirFecha("01/01/0000", &fecha));
    assert(!convertirFecha("1/12/2026", &fecha));
    assert(!convertirFecha("aa/12/2026", &fecha));

    assert(fecha.anio == 2024);

    // Pruebas de montos validos
    assert(convertirMonto("1500.50", &monto) && monto == 150050);
    assert(convertirMonto("75", &monto) && monto == 7500);
    assert(convertirMonto("20,5", &monto) && monto == 2050);
    assert(convertirMonto("0.01", &monto) && monto == 1);

    assert(convertirMonto("1000000000", &monto) &&
           monto == MAX_MONTO_CENTAVOS);

    // Arreglo de montos invalidos
    const char *invalidos[] = {
        "0",
        "-100",
        "abc",
        "12.345",
        "100.",
        "1,000.50",
        "1000000000.01",
        "99999999999999999999999999",
        "",
        ".50"
    };

    // Comprobar todos los montos invalidos
    for (size_t i = 0;
         i < sizeof(invalidos) / sizeof(invalidos[0]);
         i++)
    {
        assert(!convertirMonto(invalidos[i], &monto));
    }

    assert(monto == MAX_MONTO_CENTAVOS);

    // Pruebas de cadenas de caracteres
    assert(validarTexto("Alimentacion", MAX_CATEGORIA));
    assert(validarTexto("Compra de alimentos", MAX_DESCRIPCION));

    assert(!validarTexto("", MAX_CATEGORIA));
    assert(!validarTexto("   ", MAX_CATEGORIA));
    assert(!validarTexto("12345", 5));
    assert(validarTexto("1234", 5));
    assert(!validarTexto("a\nb", MAX_CATEGORIA));

    printf("Pruebas de validaciones completadas correctamente.\n");

    return 0;
}
