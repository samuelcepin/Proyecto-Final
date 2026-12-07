#ifndef RESUMEN_H
#define RESUMEN_H

#include <stddef.h>
#include "modelo.h"

// Estructura para almacenar los resultados financieros
typedef struct
{
    long long totalIngresos;
    long long totalGastos;
    long long balance;

    size_t cantidadIngresos;
    size_t cantidadGastos;

} ResumenFinanciero;

// Prototipos de funciones
ResumenFinanciero calcularResumen(
    const Movimiento movimientos[],
    size_t cantidad
);

void acumularMovimiento(
    ResumenFinanciero *resumen,
    const Movimiento *movimiento
);

void mostrarResumen(ResumenFinanciero resumen);

#endif