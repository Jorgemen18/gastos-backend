import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import date
from dotenv import load_dotenv
import psycopg2

# Cargar variables de entorno
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Inicializar aplicación
app = FastAPI(title="API de Gastos Compartidos")

# Configurar CORS (Permitir que el frontend hable con esta API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción aquí pondremos tu enlace
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definir la estructura de datos (Esquema Pydantic)
class Gasto(BaseModel):
    concepto: str
    monto: float
    pagador: str
    fecha: date

@app.get("/")
def home():
    return {"mensaje": "¡La API de gastos está corriendo perfectamente!"}

# Ruta para LEER los gastos
@app.get("/gastos")
def obtener_gastos():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        # Traer todos los gastos, ordenados por fecha
        cursor.execute("SELECT id, concepto, monto, pagador, fecha FROM gastos ORDER BY fecha DESC, id DESC;")
        filas = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Darle formato a los resultados
        lista_gastos = []
        for fila in filas:
            lista_gastos.append({
                "id": fila[0],
                "concepto": fila[1],
                "monto": fila[2],
                "pagador": fila[3],
                "fecha": fila[4]
            })
        return lista_gastos
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ruta para GUARDAR un nuevo gasto
@app.post("/gastos")
def crear_gasto(gasto: Gasto):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO gastos (concepto, monto, pagador, fecha) VALUES (%s, %s, %s, %s) RETURNING id;",
            (gasto.concepto, gasto.monto, gasto.pagador, gasto.fecha)
        )
        nuevo_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return {"status": "éxito", "id": nuevo_id, "mensaje": "Gasto registrado correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ruta para BORRAR un gasto
@app.delete("/gastos/{gasto_id}")
def borrar_gasto(gasto_id: int):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM gastos WHERE id = %s;", (gasto_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"mensaje": "Gasto borrado exitosamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))