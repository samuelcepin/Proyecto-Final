#ifndef DATABASE_H
#define DATABASE_H

#include <stddef.h>
#include <sqlite3.h>
#include "modelo.h"

int abrirBaseDatos(const char *ruta, sqlite3 **db);
int inicializarBaseDatos(sqlite3 *db);
void cerrarBaseDatos(sqlite3 *db);

int guardarMovimiento(sqlite3 *db, Movimiento *movimiento);

int cargarMovimientos(sqlite3 *db, Movimiento movimientos[],
                      size_t *cantidad, size_t capacidad);

#endif
