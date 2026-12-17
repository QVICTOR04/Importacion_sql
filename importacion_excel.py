import os
import urllib
import pandas as pd
import pyodbc
from sqlalchemy import create_engine, text

drive = 'ODBC Driver 18 for SQL Server'
server = 'DESKTOP-2UP7EMV'
database = 'tcontakto'
user = 'victorqs'
pasw =  'V2004'

conect_string = (f"DRIVER={{{drive}}};SERVER={server};DATABASE={database};UID={user};PWD={pasw};TrustServerCertificate=yes")
parametros = urllib.parse.quote_plus(conect_string)
eg = create_engine(f"mssql+pyodbc:///?odbc_connect={parametros}",fast_executemany=True,  # inserción mucho más rápida
                   )

def limpiar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    # Nombres de columnas: sin espacios en los extremos
    df.columns = [str(c).strip() for c in df.columns]
    # Quitar espacios en los valores de texto
    df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)
    # Celdas vacías -> NULL
    df = df.replace(r"^\s*$", None, regex=True)
    # Eliminar filas totalmente vacías
    df = df.dropna(how="all")
    return df

def contar_registros(cursor, tabla: str) -> int:
    cursor.execute(f"SELECT COUNT(*) FROM [{tabla}]")
    return cursor.fetchone()[0]

# try:
#     with eg.connect() as conexion:
#         conexion.execute(text("select 1"))
#         print("Conexion Exitosa!")
# except Exception as e:
#     print(f"Fallo de Conexion!: {e}")
#     raise SystemExit(1)

tabla_sql = 'prueba1'
ruta_excel = r"C:\Users\Victor Quiñones\Downloads\Gestiones call_33_19_10_2026-11-02_2026-11-02.xlsx"

try:
    extension = os.path.splitext(ruta_excel)[1].lower()

    if extension in ['.xls', '.xlsx']:
        df = pd.read_excel(ruta_excel, dtype=str)
    elif extension == '.csv':
        df = pd.read_csv(ruta_excel, dtype=str, encoding='utf-8', sep=',')
    else:
        raise ValueError("Formato de archivo no soportado. Usa .xls, .xlsx o .csv")

    cantidad_registrosdf = f"{df.shape[0]:,}"
    df = limpiar_dataframe(df)

    # Insertar en SQL Server (replace = borra y recrea la tabla)
    df.to_sql(tabla_sql, eg, if_exists='replace', index=False, chunksize=1000)

    # Verificar registros insertados
    with pyodbc.connect(conect_string) as conn:
        with conn.cursor() as cursor:
            cantidad_registros = contar_registros(cursor, tabla_sql)

    print(f"✅ {cantidad_registros:,} registros guardados de {cantidad_registrosdf} en la tabla {tabla_sql}")

except FileNotFoundError:
    print(f"❌ Archivo no encontrado: {ruta_excel}")
except Exception as e:
    print(f"❌ Error inesperado: {e}")