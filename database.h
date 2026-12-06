#ifndef DATABASE_H
#define DATABASE_H

#include <sqlite3.h>

int abrirBaseDatos(const char *ruta, sqlite3 **db);
int inicializarBaseDatos(sqlite3 *db);
void cerrarBaseDatos(sqlite3 *db);

#endif