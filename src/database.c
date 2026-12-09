#include <stdio.h>
#include <string.h>
#include "database.h"
#include "validaciones.h"

int abrirBaseDatos(const char *ruta, sqlite3 **db)
{
    int resultado = sqlite3_open(ruta, db);

    if (resultado != SQLITE_OK)
    {
        fprintf(stderr, "Error al abrir la base de datos: %s\n",
                *db ? sqlite3_errmsg(*db) : "Sin memoria");

        if (*db)
            sqlite3_close(*db);

        *db = NULL;
        return 0;
    }

    return 1;
}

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

    if (sqlite3_exec(db, sql, NULL, NULL, &error) != SQLITE_OK)
    {
        fprintf(stderr, "Error al crear la tabla: %s\n",
                error ? error : sqlite3_errmsg(db));

        sqlite3_free(error);
        return 0;
    }

    return 1;
}

void cerrarBaseDatos(sqlite3 *db)
{
    if (db != NULL)
        sqlite3_close(db);
}

// Guardar un movimiento con una consulta parametrizada
int guardarMovimiento(sqlite3 *db, Movimiento *movimiento)
{
    const char *sql =
        "INSERT INTO movimientos "
        "(tipo, fecha, descripcion, categoria, monto_centavos) "
        "VALUES (?, ?, ?, ?, ?);";

    sqlite3_stmt *consulta = NULL;
    char fecha[11];
    int resultado;

    if (!validarFecha(movimiento->fecha) ||
        (movimiento->tipo != INGRESO && movimiento->tipo != GASTO) ||
        !validarTexto(movimiento->descripcion, MAX_DESCRIPCION) ||
        !validarTexto(movimiento->categoria, MAX_CATEGORIA) ||
        movimiento->montoCentavos <= 0 ||
        movimiento->montoCentavos > MAX_MONTO_CENTAVOS)
        return 0;

    snprintf(fecha, sizeof(fecha), "%04d-%02d-%02d",
             movimiento->fecha.anio,
             movimiento->fecha.mes,
             movimiento->fecha.dia);

    resultado = sqlite3_prepare_v2(db, sql, -1, &consulta, NULL);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int(consulta, 1, movimiento->tipo);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_text(consulta, 2, fecha,
                                     -1, SQLITE_TRANSIENT);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_text(consulta, 3,
                                     movimiento->descripcion,
                                     -1, SQLITE_TRANSIENT);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_text(consulta, 4,
                                     movimiento->categoria,
                                     -1, SQLITE_TRANSIENT);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int64(consulta, 5,
                                      movimiento->montoCentavos);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_step(consulta);

    if (resultado != SQLITE_DONE)
    {
        fprintf(stderr, "Error al guardar movimiento: %s\n",
                sqlite3_errmsg(db));

        sqlite3_finalize(consulta);
        return 0;
    }

    movimiento->id = sqlite3_last_insert_rowid(db);

    sqlite3_finalize(consulta);

    return 1;
}

// Copiar texto de SQLite sin exceder el tamano del arreglo
static int copiarTexto(sqlite3_stmt *consulta, int columna,
                       char destino[], size_t capacidad)
{
    if (sqlite3_column_type(consulta, columna) != SQLITE_TEXT)
        return 0;

    const unsigned char *texto =
        sqlite3_column_text(consulta, columna);

    int bytes = sqlite3_column_bytes(consulta, columna);

    if (texto == NULL || bytes < 0 ||
        (size_t)bytes >= capacidad ||
        strlen((const char *)texto) != (size_t)bytes)
        return 0;

    memcpy(destino, texto, (size_t)bytes + 1);

    return 1;
}

// Recuperar movimientos y reconstruir las estructuras de C
int cargarMovimientos(sqlite3 *db, Movimiento movimientos[],
                      size_t *cantidad, size_t capacidad)
{
    const char *sql =
        "SELECT id, tipo, fecha, descripcion, categoria, monto_centavos "
        "FROM movimientos ORDER BY id;";

    sqlite3_stmt *consulta = NULL;
    size_t total = 0;

    int resultado =
        sqlite3_prepare_v2(db, sql, -1, &consulta, NULL);

    *cantidad = 0;

    if (resultado != SQLITE_OK)
    {
        fprintf(stderr, "Error al consultar movimientos: %s\n",
                sqlite3_errmsg(db));

        sqlite3_finalize(consulta);
        return 0;
    }

    while ((resultado = sqlite3_step(consulta)) == SQLITE_ROW)
    {
        Movimiento movimiento = {0};

        char fechaISO[11];
        char fechaUsuario[11];
        int tipo;

        if (total >= capacidad)
        {
            fprintf(stderr,
                    "La base supera la capacidad de movimientos.\n");

            sqlite3_finalize(consulta);
            return 0;
        }

        if (sqlite3_column_type(consulta, 0) != SQLITE_INTEGER ||
            sqlite3_column_type(consulta, 1) != SQLITE_INTEGER ||
            sqlite3_column_type(consulta, 5) != SQLITE_INTEGER ||
            !copiarTexto(consulta, 2, fechaISO, sizeof(fechaISO)) ||
            strlen(fechaISO) != 10 ||
            fechaISO[4] != '-' ||
            fechaISO[7] != '-' ||
            !copiarTexto(consulta, 3, movimiento.descripcion,
                         MAX_DESCRIPCION) ||
            !copiarTexto(consulta, 4, movimiento.categoria,
                         MAX_CATEGORIA))
        {
            fprintf(stderr, "Movimiento almacenado invalido.\n");

            sqlite3_finalize(consulta);
            return 0;
        }

        // Convertir AAAA-MM-DD a DD/MM/AAAA
        snprintf(fechaUsuario, sizeof(fechaUsuario),
                 "%.2s/%.2s/%.4s",
                 fechaISO + 8,
                 fechaISO + 5,
                 fechaISO);

        movimiento.id = sqlite3_column_int64(consulta, 0);

        tipo = sqlite3_column_int(consulta, 1);

        movimiento.tipo = (TipoMovimiento)tipo;

        movimiento.montoCentavos =
            sqlite3_column_int64(consulta, 5);

        if (movimiento.id <= 0 ||
            (tipo != INGRESO && tipo != GASTO) ||
            !convertirFecha(fechaUsuario, &movimiento.fecha) ||
            !validarTexto(movimiento.descripcion, MAX_DESCRIPCION) ||
            !validarTexto(movimiento.categoria, MAX_CATEGORIA) ||
            movimiento.montoCentavos <= 0 ||
            movimiento.montoCentavos > MAX_MONTO_CENTAVOS)
        {
            fprintf(stderr, "Movimiento almacenado invalido.\n");

            sqlite3_finalize(consulta);
            return 0;
        }

        movimientos[total] = movimiento;
        total++;
    }

    if (resultado != SQLITE_DONE)
    {
        fprintf(stderr, "Error al recuperar movimientos: %s\n",
                sqlite3_errmsg(db));

        sqlite3_finalize(consulta);
        return 0;
    }

    sqlite3_finalize(consulta);

    *cantidad = total;

    return 1;
}
