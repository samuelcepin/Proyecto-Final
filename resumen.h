#ifndef RESUMEN_H
#define RESUMEN_H

#include <stddef.h>
#include "modelo.h"

typedef struct
{
    long long totalIngresos;
    long long totalGastos;
    long long balance;

    size_t cantidadIngresos;
    size_t cantidadGastos;

} ResumenFinanciero;

ResumenFinanciero calcularResumen(
    const Movimiento movimientos[],
    size_t cantidad
);

void acumularMovimiento(
    ResumenFinanciero *resumen,
    const Movimiento *movimiento
);

void mostrarResumen(ResumenFinanciero resumen);

// Calcular el resumen entre dos fechas
ResumenFinanciero calcularResumenPeriodo(
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha inicio,
    Fecha fin
);

// Generar el reporte de siete dias
void mostrarReporteSemanal(
    const Movimiento movimientos[],
    size_t cantidad
);

#endif