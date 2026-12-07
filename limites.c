#include <stdio.h>
#include <string.h>
#include "limites.h"
#include "validaciones.h"

// Crear la tabla de limites mensuales
int inicializarLimites(sqlite3 *db)
{
    const char *sql =
        "CREATE TABLE IF NOT EXISTS limites_mensuales ("
        "mes INTEGER NOT NULL CHECK(mes BETWEEN 1 AND 12), "
        "anio INTEGER NOT NULL CHECK(anio BETWEEN 1 AND 9999), "
        "limite_centavos INTEGER NOT NULL "
        "CHECK(limite_centavos BETWEEN 1 AND 100000000000), "
        "PRIMARY KEY(mes, anio));";

    if (sqlite3_exec(db, sql, NULL, NULL, NULL) != SQLITE_OK)
    {
        fprintf(stderr, "Error al inicializar limites: %s\n",
                sqlite3_errmsg(db));

        return 0;
    }

    return 1;
}

// Guardar o actualizar un limite mensual
int guardarLimite(sqlite3 *db, int mes, int anio, long long limite)
{
    const char *sql =
        "INSERT OR REPLACE INTO limites_mensuales "
        "(mes, anio, limite_centavos) VALUES (?, ?, ?);";

    sqlite3_stmt *consulta = NULL;

    if (mes < 1 || mes > 12 ||
        anio < 1 || anio > 9999 ||
        limite <= 0 || limite > MAX_MONTO_CENTAVOS)
    {
        return 0;
    }

    int resultado = sqlite3_prepare_v2(
        db, sql, -1, &consulta, NULL
    );

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int(consulta, 1, mes);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int(consulta, 2, anio);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int64(consulta, 3, limite);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_step(consulta);

    if (resultado != SQLITE_DONE)
    {
        fprintf(stderr, "Error al guardar limite: %s\n",
                sqlite3_errmsg(db));
    }

    sqlite3_finalize(consulta);

    return resultado == SQLITE_DONE;
}

// 1: encontrado, 0: no existe, -1: error
int consultarLimite(sqlite3 *db, int mes, int anio,
                    long long *limite)
{
    const char *sql =
        "SELECT limite_centavos FROM limites_mensuales "
        "WHERE mes = ? AND anio = ?;";

    sqlite3_stmt *consulta = NULL;

    int estado = -1;

    int resultado = sqlite3_prepare_v2(
        db, sql, -1, &consulta, NULL
    );

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int(consulta, 1, mes);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_bind_int(consulta, 2, anio);

    if (resultado == SQLITE_OK)
        resultado = sqlite3_step(consulta);

    if (resultado == SQLITE_ROW)
    {
        long long valor = sqlite3_column_int64(consulta, 0);

        if (sqlite3_column_type(consulta, 0) == SQLITE_INTEGER &&
            valor > 0 && valor <= MAX_MONTO_CENTAVOS)
        {
            *limite = valor;
            estado = 1;
        }
    }
    else if (resultado == SQLITE_DONE)
    {
        estado = 0;
    }

    if (estado == -1)
        fprintf(stderr, "Error al consultar limite mensual.\n");

    sqlite3_finalize(consulta);

    return estado;
}

// Leer una linea y controlar su longitud
static int leerLinea(char entrada[], int capacidad)
{
    if (fgets(entrada, capacidad, stdin) == NULL)
        return 0;

    char *salto = strchr(entrada, '\n');

    if (salto == NULL)
    {
        int caracter;

        while ((caracter = getchar()) != '\n' &&
               caracter != EOF)
        {
        }

        return -1;
    }

    *salto = '\0';

    if (salto > entrada && salto[-1] == '\r')
        salto[-1] = '\0';

    return 1;
}

// Leer y validar un numero entero
static int leerNumero(const char *mensaje,
                      const char *error,
                      int maximo,
                      int *numero)
{
    char entrada[64];

    while (1)
    {
        printf("%s", mensaje);

        int resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 && strcmp(entrada, "0") == 0)
            return 0;

        if (resultado == 1 &&
            strlen(entrada) > 0 &&
            strlen(entrada) <= 4 &&
            strspn(entrada, "0123456789") == strlen(entrada))
        {
            int valor = 0;

            for (size_t i = 0; entrada[i] != '\0'; i++)
                valor = valor * 10 + entrada[i] - '0';

            if (valor >= 1 && valor <= maximo)
            {
                *numero = valor;
                return 1;
            }
        }

        printf("%s\n", error);
    }
}

// Mostrar un monto monetario
static void mostrarMonto(const char *mensaje,
                         long long centavos)
{
    printf("%sRD$ %lld.%02lld\n",
           mensaje,
           centavos / 100,
           centavos % 100);
}

// Comprobar los gastos respecto al limite mensual
void comprobarLimiteMensual(
    sqlite3 *db,
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha fecha)
{
    long long limite;
    long long gastos = 0;

    if (consultarLimite(
            db, fecha.mes, fecha.anio, &limite) != 1)
    {
        return;
    }

    // Acumular solamente los gastos del mes seleccionado
    for (size_t i = 0; i < cantidad; i++)
    {
        if (movimientos[i].tipo == GASTO &&
            movimientos[i].fecha.mes == fecha.mes &&
            movimientos[i].fecha.anio == fecha.anio)
        {
            gastos += movimientos[i].montoCentavos;
        }
    }

    printf("\nCONTROL DEL LIMITE MENSUAL (%02d/%04d)\n",
           fecha.mes,
           fecha.anio);

    mostrarMonto("Limite mensual: ", limite);
    mostrarMonto("Gastos acumulados: ", gastos);

    if (gastos > limite)
    {
        printf("ALERTA: Limite mensual superado.\n");

        mostrarMonto(
            "Exceso del limite: ",
            gastos - limite
        );
    }
    else if (gastos == limite)
    {
        printf("Limite mensual alcanzado.\n");
    }
    else
    {
        printf("Gastos dentro del limite mensual.\n");

        mostrarMonto(
            "Presupuesto disponible: ",
            limite - gastos
        );
    }
}

// Configurar el presupuesto de un mes
void configurarLimiteMensual(
    sqlite3 *db,
    const Movimiento movimientos[],
    size_t cantidad)
{
    int mes, anio;
    char entrada[64];
    long long limite, anterior;

    printf("\nCONFIGURACION DEL LIMITE MENSUAL\n");

    if (!leerNumero(
            "Mes (1-12) o 0 para cancelar: ",
            "Mes invalido. Intente nuevamente.",
            12,
            &mes) ||
        !leerNumero(
            "Anio (1-9999) o 0 para cancelar: ",
            "Anio invalido. Intente nuevamente.",
            9999,
            &anio))
    {
        printf("Configuracion cancelada.\n");
        return;
    }

    // Consultar si ya existe un limite
    int estado = consultarLimite(db, mes, anio, &anterior);

    if (estado == -1)
        return;

    if (estado == 1)
        mostrarMonto("Limite actual: ", anterior);

    else
        printf("No hay limite configurado para este mes.\n");

    // Solicitar el nuevo limite
    while (1)
    {
        printf("Nuevo limite en RD$ (0 para cancelar): ");

        int resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0 ||
            (resultado == 1 && strcmp(entrada, "0") == 0))
        {
            printf("Configuracion cancelada.\n");
            return;
        }

        if (resultado == 1 &&
            convertirMonto(entrada, &limite))
        {
            break;
        }

        printf("Limite invalido. Intente nuevamente.\n");
    }

    if (!guardarLimite(db, mes, anio, limite))
    {
        printf("No se pudo guardar el limite mensual.\n");
        return;
    }

    printf("Limite mensual guardado correctamente.\n");

    Fecha fecha = {1, mes, anio};

    comprobarLimiteMensual(
        db,
        movimientos,
        cantidad,
        fecha
    );
}
