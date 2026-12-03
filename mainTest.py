import pandas as pd
import numpy as np
import json
from typing import Optional
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Query
from fastapi.testclient import TestClient

# Carregar el dataset del Titanic
DATASET_PATH = './dataset/titanic3.csv'
df_titanic = pd.read_csv(DATASET_PATH)

# Reemplaçar valors nuls np.nan per None per garantir compatibilitat amb JSON
df_titanic = df_titanic.replace({np.nan: None})

print(f"✅ Dataset carregat correctament amb {len(df_titanic)} passatgers i {len(df_titanic.columns)} columnes.")
df_titanic.head(3)

# Crear la instància de l'API
app = FastAPI(
    title="API RESTful del Titanic",
    description="API interactiva per consultar i gestionar passatgers del Titanic",
    version="1.0.0"
)

@app.get("/", tags=["General"])
def inici():
    """Endpoint d'acollida amb informació general de l'API."""
    return {
        "missatge": "Benvingut/da a l'API del Titanic!",
        "total_passatgers": len(df_titanic),
        "documentacio_interactiva": "/docs"
    }

#Clase per a preparar el dataset
class PassatgerCreate(BaseModel):
    pclass: int = Field(..., ge=1, le=3, description="Classe del passatger (1, 2 o 3)")
    survived: int = Field(..., ge=0, le=1, description="Supervivència (0 = Mort, 1 = Supervivent)")
    name: str = Field(..., description="Nom complet del passatger")
    sex: str = Field(..., description="Sexe ('female' o 'male')")
    age: Optional[float] = Field(None, ge=0, description="Edat en anys")
    sibsp: int = Field(0, ge=0, description="Nombre de germans/cònjocs a bord")
    parch: int = Field(0, ge=0, description="Nombre de pares/fills a bord")
    ticket: Optional[str] = None
    fare: Optional[float] = Field(None, ge=0, description="Preu del bitllet")
    cabin: Optional[str] = None
    embarked: Optional[str] = Field(None, description="Port d'embarcament (C, Q, S)")

#Filtres
@app.get("/passatgers", tags=["Passatgers"])
def llistar_passatgers(
    skip: int = Query(0, ge=0, description="Nombre de registres a saltar"),
    limit: int = Query(10, ge=1, le=100, description="Nombre màxim de registres a retornar"),
    survived: Optional[int] = Query(None, ge=0, le=1, description="Filtrar per supervivència (0 o 1)"),
    pclass: Optional[int] = Query(None, ge=1, le=3, description="Filtrar per classe (1, 2 o 3)"),
    sex: Optional[str] = Query(None, description="Filtrar per sexe ('male' o 'female')"),
    search: Optional[str] = Query(None, description="Cerca textual pel nom")
):
    filtered = df_titanic.copy()

    if survived is not None:
        filtered = filtered[filtered['survived'] == survived]
    if pclass is not None:
        filtered = filtered[filtered['pclass'] == pclass]
    if sex:
        filtered = filtered[filtered['sex'].astype(str).str.lower() == sex.lower()]
    if search:
        filtered = filtered[filtered['name'].astype(str).str.contains(search, case=False, na=False)]

    total_coincidencies = len(filtered)
    resultats = filtered.iloc[skip : skip + limit].to_dict(orient="records")

    return {
        "total_coincidencies": total_coincidencies,
        "skip": skip,
        "limit": limit,
        "resultats": resultats
    }
@app.get("/passatgers/{passatger_id}", tags=["Passatgers"])
def detall_passatger(passatger_id: int):
    if passatger_id < 0 or passatger_id >= len(df_titanic):
        raise HTTPException(
            status_code=404,
            detail=f"El passatger amb ID {passatger_id} no s'ha trobat a la base de dades."
        )

    passatger = df_titanic.iloc[passatger_id].to_dict()
    return {"passatger_id": passatger_id, "dades": passatger}

#estadistiques
@app.get("/estadistiques", tags=["Analítica"])
def obtenir_estadistiques():
    total = len(df_titanic)
    supervivents = int(df_titanic['survived'].sum())

    # Desglossament per sexe
    sexe_stats = {}
    for s in ['female', 'male']:
        sub = df_titanic[df_titanic['sex'] == s]
        tot_s = len(sub)
        sup_s = int(sub['survived'].sum())
        sexe_stats[s] = {
            "total": tot_s,
            "supervivents": sup_s,
            "percentatge_supervivencia": round((sup_s / tot_s * 100), 2) if tot_s > 0 else 0
        }

    return {
        "total_passatgers": total,
        "total_supervivents": supervivents,
        "taxa_supervivencia_global_pct": round((supervivents / total * 100), 2),
        "edat_mitjana_anys": round(float(df_titanic['age'].dropna().mean()), 2),
        "preu_mitja_bitllet": round(float(df_titanic['fare'].dropna().mean()), 2),
        "supervivencia_per_sexe": sexe_stats
    }

#Creació i eliminació
@app.post("/passatgers", status_code=201, tags=["Passatgers"])
def crear_passatger(passatger: PassatgerCreate):
    global df_titanic
    nou_dict = passatger.dict()
    df_titanic = pd.concat([df_titanic, pd.DataFrame([nou_dict])], ignore_index=True)
    nou_id = len(df_titanic) - 1
    return {
        "missatge": "Passatger afegit amb èxit",
        "passatger_id": nou_id,
        "dades": nou_dict
    }

@app.delete("/passatgers/{passatger_id}", tags=["Passatgers"])
def eliminar_passatger(passatger_id: int):
    global df_titanic
    if passatger_id < 0 or passatger_id >= len(df_titanic):
        raise HTTPException(status_code=404, detail="Passatger no trobat")

    df_titanic = df_titanic.drop(index=passatger_id).reset_index(drop=True)
    return {"missatge": f"Passatger amb ID {passatger_id} eliminat correctament."}