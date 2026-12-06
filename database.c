#include <stdio.h>
#include "database.h"

// Abrir o crear la base de datos
int abrirBaseDatos(const char *ruta, sqlite3 **db)
{
    int resultado = sqlite3_open(ruta, db);

    if (resultado != SQLITE_OK)
    {
        fprintf(stderr,
                "Error al abrir la base de datos: %s\n",
                *db ? sqlite3_errmsg(*db) : "Sin memoria");

        if (*db)
            sqlite3_close(*db);

        *db = NULL;

        return 0;
    }

    return 1;
}

// Crear las tablas necesarias
int inicializarBaseDatos(sqlite3 *db)
{
    const char *sql =
        "CREATE TABLE IF NOT EXISTS movimientos ("
        "id INTEGER PRIMARY KEY, "
        "tipo INTEGER NOT NULL CHECK(tipo IN (1, 2)), "
        "fecha TEXT NOT NULL, "
        "descripcion TEXT NOT NULL, "
        "categoria TEXT NOT NULL, "
        "monto_centavos INTEGER NOT NULL "
        "CHECK(monto_centavos BETWEEN 1 AND 100000000000)"
        ");";

    char *error = NULL;

    int resultado = sqlite3_exec(
        db, sql, NULL, NULL, &error
    );

    if (resultado != SQLITE_OK)
    {
        fprintf(stderr,
                "Error al crear la tabla: %s\n",
                error ? error : sqlite3_errmsg(db));

        sqlite3_free(error);

        return 0;
    }

    return 1;
}

// Cerrar la conexion
void cerrarBaseDatos(sqlite3 *db)
{
    if (db != NULL)
        sqlite3_close(db);
}