#include <stdio.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <curl/curl.h>
#include "divisas.h"

#ifndef URL_DIVISAS
#define URL_DIVISAS "https://open.er-api.com/v6/latest/USD"
#endif

#define MAX_RESPUESTA 32768

typedef struct
{
    char datos[MAX_RESPUESTA];
    size_t usados;

} RespuestaHTTP;

typedef struct
{
    double tasa;
    char actualizacion[64];
    sqlite3_int64 proximaActualizacion;

} TasaCambio;

// Recibir los datos enviados por el servidor
static size_t recibirDatos(
    char *datos,
    size_t tamano,
    size_t cantidad,
    void *usuario)
{
    RespuestaHTTP *respuesta = usuario;

    size_t espacio =
        sizeof(respuesta->datos) - 1 - respuesta->usados;

    if (tamano != 0 && cantidad > espacio / tamano)
        return 0;

    size_t bytes = tamano * cantidad;

    memcpy(
        respuesta->datos + respuesta->usados,
        datos,
        bytes
    );

    respuesta->usados += bytes;
    respuesta->datos[respuesta->usados] = '\0';

    return bytes;
}

// Descargar la respuesta utilizando libcurl
static int descargarRespuesta(RespuestaHTTP *respuesta)
{
    if (curl_global_init(CURL_GLOBAL_DEFAULT) != CURLE_OK)
        return 0;

    CURL *curl = curl_easy_init();

    int correcto = 0;
    long codigo = 0;

    if (curl != NULL)
    {
        if (curl_easy_setopt(curl, CURLOPT_URL,
                             URL_DIVISAS) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_CONNECTTIMEOUT,
                             5L) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_TIMEOUT,
                             8L) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_FAILONERROR,
                             1L) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION,
                             recibirDatos) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_WRITEDATA,
                             respuesta) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_SSL_VERIFYPEER,
                             1L) == CURLE_OK &&

            curl_easy_setopt(curl, CURLOPT_SSL_VERIFYHOST,
                             2L) == CURLE_OK)
        {
            if (curl_easy_perform(curl) == CURLE_OK &&

                curl_easy_getinfo(
                    curl,
                    CURLINFO_RESPONSE_CODE,
                    &codigo) == CURLE_OK &&

                codigo == 200)
            {
                correcto = 1;
            }
        }

        curl_easy_cleanup(curl);
    }

    curl_global_cleanup();

    return correcto;
}

// Extraer la tasa de cambio de la respuesta JSON
static int extraerTasa(
    sqlite3 *db,
    const RespuestaHTTP *respuesta,
    TasaCambio *tasa)
{
    const char *sql =
        "SELECT json_extract(?1, '$.result'), "
        "json_extract(?1, '$.base_code'), "
        "json_extract(?1, '$.rates.DOP'), "
        "json_extract(?1, '$.time_last_update_utc'), "
        "json_extract(?1, '$.time_next_update_unix');";

    sqlite3_stmt *consulta = NULL;

    int correcto = 0;

    if (memchr(respuesta->datos, '\0',
               respuesta->usados) != NULL)
    {
        return 0;
    }

    if (sqlite3_prepare_v2(
            db, sql, -1, &consulta, NULL) != SQLITE_OK)
    {
        return 0;
    }

    if (sqlite3_bind_text(
            consulta,
            1,
            respuesta->datos,
            (int)respuesta->usados,
            SQLITE_TRANSIENT) == SQLITE_OK &&

        sqlite3_step(consulta) == SQLITE_ROW)
    {
        int tipo = sqlite3_column_type(consulta, 2);

        if (sqlite3_column_type(consulta, 0) == SQLITE_TEXT &&
            sqlite3_column_type(consulta, 1) == SQLITE_TEXT &&
            (tipo == SQLITE_INTEGER || tipo == SQLITE_FLOAT) &&
            sqlite3_column_type(consulta, 3) == SQLITE_TEXT &&
            sqlite3_column_type(consulta, 4) == SQLITE_INTEGER)
        {
            const char *resultado =
                (const char *)sqlite3_column_text(consulta, 0);

            const char *base =
                (const char *)sqlite3_column_text(consulta, 1);

            double valor =
                sqlite3_column_double(consulta, 2);

            const char *fecha =
                (const char *)sqlite3_column_text(consulta, 3);

            int longitud =
                sqlite3_column_bytes(consulta, 3);

            sqlite3_int64 proxima =
                sqlite3_column_int64(consulta, 4);

            // Validar los datos recibidos
            if (resultado && base && fecha &&
                strcmp(resultado, "success") == 0 &&
                strcmp(base, "USD") == 0 &&
                isfinite(valor) && valor > 0 &&
                longitud > 0 &&
                longitud < (int)sizeof(tasa->actualizacion) &&
                proxima > 0)
            {
                int fechaValida = 1;

                for (int i = 0; i < longitud; i++)
                {
                    if ((unsigned char)fecha[i] < 32 ||
                        (unsigned char)fecha[i] > 126)
                    {
                        fechaValida = 0;
                    }
                }

                if (fechaValida)
                {
                    tasa->tasa = valor;

                    memcpy(
                        tasa->actualizacion,
                        fecha,
                        (size_t)longitud
                    );

                    tasa->actualizacion[longitud] = '\0';

                    tasa->proximaActualizacion = proxima;

                    correcto = 1;
                }
            }
        }
    }

    sqlite3_finalize(consulta);

    return correcto;
}

// Consultar y mostrar la tasa de cambio
void mostrarTasaCambio(sqlite3 *db)
{
    static TasaCambio cache = {0};

    time_t ahora = time(NULL);

    printf("\nCONSULTA DE DIVISAS\n");

    // Reutilizar la tasa durante la sesion
    if (cache.tasa > 0 &&
        ahora != (time_t)-1 &&
        cache.proximaActualizacion > (sqlite3_int64)ahora)
    {
        printf("Tasa recuperada de la memoria de la sesion.\n");
    }
    else
    {
        RespuestaHTTP respuesta = {0};
        TasaCambio nueva = {0};

        if (!descargarRespuesta(&respuesta))
        {
            printf("No se pudo consultar la tasa de cambio.\n");
            return;
        }

        if (!extraerTasa(db, &respuesta, &nueva))
        {
            printf("Respuesta de divisas invalida.\n");
            return;
        }

        cache = nueva;
    }

    printf("1 USD = RD$ %.4f\n", cache.tasa);

    printf("Actualizacion UTC: %s\n",
           cache.actualizacion);

    printf("Tasa referencial, no incluye comisiones.\n");

    printf("Fuente: Rates By Exchange Rate API\n");
    printf("https://www.exchangerate-api.com\n");
}