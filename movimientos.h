#ifndef MOVIMIENTOS_H
#define MOVIMIENTOS_H

#include <stddef.h>
#include "modelo.h"

#define MAX_MOVIMIENTOS 1000

int registrarIngreso(Movimiento movimientos[],
                    size_t *cantidad,
                    size_t capacidad);

int registrarGasto(Movimiento movimientos[],
                  size_t *cantidad,
                  size_t capacidad);

#endif