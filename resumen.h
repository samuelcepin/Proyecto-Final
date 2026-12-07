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

// Estructura para acumular gastos por categoria
typedef struct
{
    char nombre[MAX_CATEGORIA];
    long long totalCentavos;
    size_t cantidadGastos;

} CategoriaGasto;

ResumenFinanciero calcularResumen(
    const Movimiento movimientos[],
    size_t cantidad
);

void acumularMovimiento(
    ResumenFinanciero *resumen,
    const Movimiento *movimiento
);

void mostrarResumen(ResumenFinanciero resumen);

ResumenFinanciero calcularResumenPeriodo(
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha inicio,
    Fecha fin
);

void mostrarReporteSemanal(
    const Movimiento movimientos[],
    size_t cantidad
);

void mostrarReporteMensual(
    const Movimiento movimientos[],
    size_t cantidad
);

void mostrarCategorias(
    const Movimiento movimientos[],
    size_t cantidad
);

#endif
