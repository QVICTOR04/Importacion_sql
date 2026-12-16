import pandas as pd
from sqlalchemy import create_engine, text
import pyodbc
import urllib

#parametros sql server
drive = 'ODBC Driver 18 for SQL Server'
server = 'DESKTOP-2UP7EMV'
database = 'tcontakto'
user = 'victorqs'
pasw = 'V2004'

conect_string = f"DRIVER={drive};SERVER={server};DATABASE={database};UID={user};PWD={pasw};TrustServerCertificate=yes"
parametros = urllib.parse.quote_plus(conect_string)
eg = create_engine(f"mssql+pyodbc:///?odbc_connect={parametros}")

try:
    with eg.connect() as conexion:
        resultado = conexion.execute(text("select 1"))
        print("Conexion Exitosa!")
except Exception as e:
    print("Fallo de Conexion!")

tabla_sql = 'nombre_tabla'
ruta_excel = 'C://'
