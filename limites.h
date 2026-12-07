#ifndef LIMITES_H
#define LIMITES_H

#include <stddef.h>
#include <sqlite3.h>
#include "modelo.h"

int inicializarLimites(sqlite3 *db);

int guardarLimite(
    sqlite3 *db,
    int mes,
    int anio,
    long long limite
);

int consultarLimite(
    sqlite3 *db,
    int mes,
    int anio,
    long long *limite
);

void configurarLimiteMensual(
    sqlite3 *db,
    const Movimiento movimientos[],
    size_t cantidad
);

void comprobarLimiteMensual(
    sqlite3 *db,
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha fecha
);

#endif