#ifndef MOVIMIENTOS_H
#define MOVIMIENTOS_H

#include <stddef.h>
#include <sqlite3.h>
#include "modelo.h"

#define MAX_MOVIMIENTOS 1000

int registrarIngreso(sqlite3 *db, Movimiento movimientos[],
                     size_t *cantidad, size_t capacidad);

int registrarGasto(sqlite3 *db, Movimiento movimientos[],
                   size_t *cantidad, size_t capacidad);

#endif
