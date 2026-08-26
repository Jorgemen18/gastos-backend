import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
import psycopg2

# Cargar variables de entorno
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Inicializar aplicación
app = FastAPI(title="API de Gastos Compartidos")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MODELOS BLINDADOS (Anti Error 422) ---
class Gasto(BaseModel):
    concepto: str
    monto: float
    pagador: str
    fecha: str
    tipo: str = "shared"
    beneficiario: Optional[str] = None

class Liquidacion(BaseModel):
    id: str
    pagador: Optional[str] = ""
    receptor: Optional[str] = ""
    monto: Optional[float] = 0.0
    fecha: Optional[str] = ""
    nota: Optional[str] = ""
    note: Optional[str] = "" # Acepta "note" por si React lo envía en inglés

class Servicio(BaseModel):
    id: str
    concepto: Optional[str] = ""
    monto: Optional[float] = 0.0
    pagador: Optional[str] = ""
    fecha: Optional[str] = ""
    status: Optional[str] = "pending"
    recurring: Optional[bool] = False
    recurringGroupId: Optional[str] = ""

@app.get("/")
def home():
    return {"mensaje": "¡API lista y blindada!"}

# ================= GASTOS =================
@app.get("/gastos")
def obtener_gastos():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("SELECT id, concepto, monto, pagador, fecha FROM gastos ORDER BY fecha DESC, id DESC;")
        filas = cursor.fetchall()
        cursor.close()
        conn.close()
        
        lista = []
        for f in filas:
            lista.append({
                "id": str(f[0]), 
                "concepto": f[1], 
                "monto": float(f[2]), 
                "pagador": f[3], 
                "fecha": str(f[4]), 
                "tipo": "shared", 
                "beneficiario": None
            })
        return lista
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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
        return {"status": "éxito", "id": str(nuevo_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/gastos/{gasto_id}")
def borrar_gasto(gasto_id: str):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM gastos WHERE id = %s;", (gasto_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"mensaje": "Borrado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ================= LIQUIDACIONES =================
@app.get("/liquidaciones")
def obtener_liquidaciones():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("SELECT id, pagador, receptor, monto, fecha, nota FROM liquidaciones;")
        filas = cursor.fetchall()
        cursor.close()
        conn.close()
        
        lista = []
        for f in filas:
            lista.append({
                "id": str(f[0]), 
                "pagador": f[1], 
                "receptor": f[2], 
                "monto": float(f[3]), 
                "fecha": str(f[4]), 
                "note": f[5] or ""
            })
        return lista
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/liquidaciones")
def crear_liquidacion(liq: Liquidacion):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        texto_nota = liq.nota if liq.nota else liq.note
        cursor.execute(
            "INSERT INTO liquidaciones (id, pagador, receptor, monto, fecha, nota) VALUES (%s, %s, %s, %s, %s, %s);",
            (liq.id, liq.pagador, liq.receptor, liq.monto, liq.fecha, texto_nota)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"status": "éxito"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/liquidaciones/{liq_id}")
def borrar_liquidacion(liq_id: str):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM liquidaciones WHERE id = %s;", (liq_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"mensaje": "Borrado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ================= SERVICIOS =================
@app.get("/servicios")
def obtener_servicios():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("SELECT id, concepto, monto, pagador, fecha, status, recurring, recurringgroupid FROM servicios;")
        filas = cursor.fetchall()
        cursor.close()
        conn.close()
        
        lista = []
        for f in filas:
            lista.append({
                "id": str(f[0]), 
                "concepto": f[1], 
                "monto": float(f[2]), 
                "pagador": f[3],
                "fecha": str(f[4]), 
                "status": f[5], 
                "recurring": f[6], 
                "recurringGroupId": f[7]
            })
        return lista
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/servicios")
def crear_servicio(serv: Servicio):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO servicios (id, concepto, monto, pagador, fecha, status, recurring, recurringgroupid) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);",
            (serv.id, serv.concepto, serv.monto, serv.pagador, serv.fecha, serv.status, serv.recurring, serv.recurringGroupId)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"status": "éxito"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/servicios/{serv_id}")
def borrar_servicio(serv_id: str):
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM servicios WHERE id = %s;", (serv_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"mensaje": "Borrado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))