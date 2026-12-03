import os
import sys
from typing import Optional
import pandas as pd
import numpy as np
import json
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

# ---- Inicialització de la app FastAPI ------------------------------------------------------------

app = FastAPI(
    title="API de Gestió del Dataset Titanic",
    description="API RESTful amb operacions CRUD, filtratge, paginació i validació Pydantic.",
    version="1.0.0"
)

# ------------------- MODELS DE DADES (PYDANTIC): clases --------------------------------------------

class PassatgerCreate(BaseModel):
    pclass: int = Field(..., ge=1, le=3, description="Classe del bitllet (1, 2 o 3)")
    survived: int = Field(..., ge=0, le=1, description="Supervivència (0 = No, 1 = Sí)")
    name: str = Field(..., min_length=2, max_length=150, description="Nom complet del passatger")
    sex: str = Field(..., pattern="^(male|female)$", description="Sexe ('male' o 'female')")
    age: Optional[float] = Field(None, ge=0, le=120, description="Edat en anys (0 a 120)")
    fare: Optional[float] = Field(None, ge=0, description="Tarifa pagada pel bitllet")

class Passatger(PassatgerCreate):
    id: int = Field(..., description="Identificador únic (Clau Primària)")

# -------------------- CÀRREGA DEL Dataset / Font de Dades: -------------------------------------------

CSV_FILE = "./dataset/titanic3.csv"   # Ruta a l'arxiu csv amb les dades

db: list[dict] = []    # Inicialització i declaració de la variable db com diccionari de dades on es guarden els registres

def carregar_dades():  # Funció per carregar les dades
    global db
    if not os.path.exists(CSV_FILE):
        print(f"\n[ERROR CRÍTIC] No s'ha trobat l'arxiu '{CSV_FILE}' al directori actual.")
        print("Assegura't que el fitxer CSV estigui a la mateixa carpeta que main.py abans d'iniciar el servidor.\n")
        sys.exit(1)  # Atura l'execució del servidor amb codi d'error

    try:
        df = pd.read_csv(CSV_FILE) # Carrega del dataframe df amb les dades del csv
        columnes = ["pclass", "survived", "name", "sex", "age", "fare"]   # Neteja de dades del dataframe
        df = df[columnes].dropna(subset=["pclass", "survived", "name", "sex"])
        
        registres = df.to_dict(orient="records")   # es guarden els registres amb format json i es declara Clau primaria idx per a que funcionin els Endpoints per llistar i eliminar
        for idx, reg in enumerate(registres, start=1):
            reg["id"] = idx
            reg["pclass"] = int(reg["pclass"])
            reg["survived"] = int(reg["survived"])
            reg["name"] = str(reg["name"]).strip()
            reg["sex"] = str(reg["sex"]).strip().lower()
            reg["age"] = None if pd.isna(reg["age"]) else float(reg["age"])
            reg["fare"] = None if pd.isna(reg["fare"]) else float(reg["fare"])
        db = registres
        print(f"[OK] S'han carregat {len(db)} registres correctament des de '{CSV_FILE}'.")
    except Exception as e:
        print(f"\n[ERROR CRÍTIC] Error en llegir o processar '{CSV_FILE}': {e}\n")
        sys.exit(1)

carregar_dades()

# ---------------------- ENDPOINTS -------------------------------------------------

@app.get("/", tags=["General"])           # Informativa
def informacio_general():
    """Retorna informació bàsica de l'API i el total de registres."""
    return {
        "missatge": "Benvingut a l'API REST del dataset Titanic!",
        "total_registres": len(db),
        "documentacio": "/docs"
    }

# Llistar elements amb paginació

@app.get("/elements", response_model=list[Passatger], tags=["Elements"])   
def obtenir_elements(
    cerca: Optional[str] = Query(None, description="Cerca parcial pel nom del passatger"),
    sex: Optional[str] = Query(None, description="Filtra per sexe (male/female)"),
    pclass: Optional[int] = Query(None, ge=1, le=3, description="Filtra per classe (1, 2 o 3)"),
    survived: Optional[int] = Query(None, ge=0, le=1, description="Filtra per supervivència (0 o 1)"),
    skip: int = Query(0, ge=0, description="Nombre de registres a ometre (paginació)"),
    limit: int = Query(10, ge=1, le=100, description="Nombre màxim de registres a retornar")
):
    """Llista registres aplicant cerca, filtres d'atributs i paginació obligatòria."""
    resultats = db

    if cerca:
        resultats = [r for r in resultats if cerca.lower() in r["name"].lower()]
    if sex:
        resultats = [r for r in resultats if r["sex"].lower() == sex.lower()]
    if pclass is not None:
        resultats = [r for r in resultats if r["pclass"] == pclass]
    if survived is not None:
        resultats = [r for r in resultats if r["survived"] == survived]

    return resultats[skip : skip + limit]

# Mostra iformació d'un element en concret  GET

@app.get("/elements/{id}", response_model=Passatger, tags=["Elements"]) 
def obtenir_element_per_id(id: int):
    """Retorna un únic registre a partir de la seva clau primària (ID)."""
    for registre in db:
        if registre["id"] == id:
            return registre
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No s'ha trobat cap element amb l'ID {id}"
    )

# Crea un nou element POST

@app.post("/elements", response_model=Passatger, status_code=status.HTTP_201_CREATED, tags=["Elements"])
def crear_element(nou_passatger: PassatgerCreate):
    """Crea un nou registre validat amb Pydantic i retorna codi 201 Created."""
    nou_id = max((r["id"] for r in db), default=0) + 1 # Incrementar el id per evitar duplicats
    registre_complet = {"id": nou_id, **nou_passatger.model_dump()}
    db.append(registre_complet)
    return registre_complet

# Elimina un element DELETE

@app.delete("/elements/{id}", status_code=status.HTTP_200_OK, tags=["Elements"])
def eliminar_element(id: int):
    """Elimina un registre existent per ID o retorna 404 si no existeix."""
    for index, registre in enumerate(db):
        if registre["id"] == id:
            eliminat = db.pop(index)
            return {"missatge": f"Element amb ID {id} eliminat correctament", "element": eliminat}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No s'ha pogut eliminar: l'element amb ID {id} no existeix"
    )