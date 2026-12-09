#include <stdio.h>
#include <string.h>
#include <assert.h>
#include "../src/modelo.h"

int main(void)
{
    Movimiento ingreso = {0};
    Movimiento gasto = {0};

    // Datos de prueba de un ingreso
    ingreso.id = 1;
    ingreso.tipo = INGRESO;
    ingreso.fecha.dia = 5;
    ingreso.fecha.mes = 12;
    ingreso.fecha.anio = 2026;
    strcpy(ingreso.descripcion, "Salario");
    strcpy(ingreso.categoria, "Trabajo");
    ingreso.montoCentavos = 2500000;

    // Datos de prueba de un gasto
    gasto.id = 2;
    gasto.tipo = GASTO;
    gasto.fecha = ingreso.fecha;
    strcpy(gasto.descripcion, "Compra de alimentos");
    strcpy(gasto.categoria, "Alimentacion");
    gasto.montoCentavos = 150000;

    // Comprobacion de los datos
    assert(ingreso.tipo == INGRESO);
    assert(gasto.tipo == GASTO);
    assert(ingreso.fecha.dia == 5);
    assert(gasto.fecha.mes == 12);
    assert(ingreso.montoCentavos == 2500000);
    assert(gasto.montoCentavos == 150000);
    assert(strcmp(gasto.categoria, "Alimentacion") == 0);

    printf("Prueba de estructuras completada correctamente.\n");

    return 0;
}
