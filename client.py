import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE_URL = "http://127.0.0.1:8000"  # Servidor

# -------------------- COMPROVACIÓ INICIAL I PAGINACIÓ AUTOMÀTICA -------------------------

def executar_client():
    print("Connectant amb l'API i descarregant dades paginades...")
    try:
        res_info = requests.get(f"{BASE_URL}/")
        res_info.raise_for_status()
        info = res_info.json()
        total_esperat = info["total_registres"]
        print(f"   -> Connexió correcta. Registres totals al servidor: {total_esperat}")
    except requests.exceptions.RequestException as e:
        print(f"❌ No s'ha pogut connectar amb el servidor: {e}")
        return

    tots_els_registres = []
    skip = 0
    limit = 50  # Mida de cada pàgina

    while True:
        params = {"skip": skip, "limit": limit}
        resposta = requests.get(f"{BASE_URL}/elements", params=params)
        resposta.raise_for_status()
        lot = resposta.json()

        if not lot:
            break  # Ja no queden més registres per descarregar

        tots_els_registres.extend(lot)
        skip += limit

    print(f"   -> Descàrrega completada: {len(tots_els_registres)} registres obtinguts.\n")

    # -------------------------- ESTRUCTURACIÓ AMB PANDAS I AGREGACIÓ  ESTADÍSTICA ------------------

    print("Processant dades amb Pandas...")
    df = pd.DataFrame(tots_els_registres)

    # Neteja de valors nuls: imputem edat i tarifa amb la mediana per no perdre files
    df["age"] = df["age"].fillna(df["age"].median())
    df["fare"] = df["fare"].fillna(df["fare"].median())
    df.dropna(subset=["pclass", "survived", "sex"], inplace=True)

    # Agregació estadística: Taxa de supervivència (%) i edat mitjana per classe i sexe
    resum_estadistic = df.groupby(["pclass", "sex"]).agg(
        total_passatgers=("id", "count"),
        taxa_supervivencia=("survived", lambda x: round(x.mean() * 100, 2)),
        edat_mitjana=("age", lambda x: round(x.mean(), 1)),
        tarifa_mitjana=("fare", lambda x: round(x.mean(), 2))
    ).reset_index()

    # Estadistiques

    print("   -> Resum estadístic per Classe i Sexe:")
    print(resum_estadistic.to_string(index=False))
    print()

    # Visualització amb Matplotlib amb una nova agregació (franja d'edat)
    
    print("Generant panell visual amb Matplotlib...")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))
    fig.suptitle("Anàlisi del Dataset Titanic (Dades via FastAPI)", fontsize=15, fontweight="bold")

    # ------------------ NOVA AGREGACIÓ: MORTALITAT PER FRANJA D'EDAT ---------------------
    # Creem grups d'edat: Infants (0-12), Joves (13-25), Adults (26-50), Gent Gran (51+)
    franges = [0, 12, 25, 50, 120]
    etiquetes = ["Infants (0-12)", "Joves (13-25)", "Adults (26-50)", "Gent Gran (51+)"]
    df["franja_edat"] = pd.cut(df["age"], bins=franges, labels=etiquetes, include_lowest=True)

    resum_edat_mort = df.groupby("franja_edat", observed=False).agg(
        total_passatgers=("id", "count"),
        supervivents=("survived", "sum"),
        morts=("survived", lambda x: (x == 0).sum()),
        taxa_mortalitat_pct=("survived", lambda x: round((1 - x.mean()) * 100, 2)),
        edat_mitjana_grup=("age", lambda x: round(x.mean(), 1))
    ).reset_index()

    print("\n   -> Resum estadístic de Mortalitat per Franja d'Edat:")
    print(resum_edat_mort.to_string(index=False))

    # Gràfic 1: Barres agrupades de supervivència per classe i sexe (ax1)
    pivot_surv = df.pivot_table(index="pclass", columns="sex", values="survived", aggfunc="mean") * 100
    pivot_surv.plot(kind="bar", ax=ax1, color=["#e01da9", "#3498db"], edgecolor="black")
    ax1.set_title("Taxa de Supervivència (%) per Classe i Sexe")
    ax1.set_xlabel("Classe del Bitllet (1a, 2a, 3a)")
    ax1.set_ylabel("Supervivència (%)")
    ax1.set_xticklabels(["1a Classe", "2a Classe", "3a Classe"], rotation=0)
    ax1.legend(title="Sexe", labels=["Dona (female)", "Home (male)"])
    ax1.grid(axis="y", linestyle="--", alpha=0.6)

    # Gràfic 2: Boxplot de la distribució d'edats per classe (ax2)
    dades_boxplot = [df[df["pclass"] == c]["age"] for c in sorted(df["pclass"].unique())]
    ax2.boxplot(dades_boxplot, tick_labels=["1a Classe", "2a Classe", "3a Classe"], patch_artist=True,
                boxprops=dict(facecolor="#2ecc71", alpha=0.7))
    ax2.set_title("Distribució d'Edats per Classe")
    ax2.set_xlabel("Classe del Bitllet")
    ax2.set_ylabel("Edat (anys)")
    ax2.grid(axis="y", linestyle="--", alpha=0.6)

    # Gráfic 3: Barres agrupades de supervivents per franja d'edat
    ax3.set_title("Morts vs. Supervivents per Franja d'Edat")
    ax3.set_xlabel("Franja d'Edat")
    ax3.set_ylabel("Nombre de Passatgers")
    ax3.tick_params(axis="x", rotation=15)
    ax3.legend(["Morts (0)", "Supervivents (1)"])
    ax3.grid(axis="y", linestyle="--", alpha=0.6)

    resum_plot = resum_edat_mort.set_index("franja_edat")[["morts", "supervivents"]]
    resum_plot.plot(kind="bar", ax=ax3, color=["#e7ee32", "#27ae60"], edgecolor="black")
    

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    nom_imatge = "analisi_titanic.png"
    plt.savefig(nom_imatge, dpi=300)
    plt.close()
    print(f"   -> Gràfic desat correctament com a '{nom_imatge}'.\n")

    # --- PROVES DE CREACIÓ (POST) I ELIMINACIÓ (DELETE) ---
    print("4. Executant proves CRUD (POST + DELETE)...")
    nou_passatger = {
        "pclass": 1,
        "survived": 1,
        "name": "Passatger Test Automatitzat",
        "sex": "female",
        "age": 29.5,
        "fare": 120.0
    }

    # Petició POST
    res_post = requests.post(f"{BASE_URL}/elements", json=nou_passatger)
    if res_post.status_code == 201:
        creat = res_post.json()
        id_creat = creat["id"]
        print(f"   -> [POST 201 Created] Registre creat amb ID: {id_creat} ({creat['name']})")

        # Petició DELETE posterior sobre el mateix ID
        res_delete = requests.delete(f"{BASE_URL}/elements/{id_creat}")
        if res_delete.status_code == 200:
            print(f"   -> [DELETE 200 OK] Registre amb ID {id_creat} eliminat correctament.")
        else:
            print(f"   -> [ERROR DELETE] Codi inesperat: {res_delete.status_code}")
    else:
        print(f"   -> [ERROR POST] No s'ha pogut crear el registre: {res_post.status_code} - {res_post.text}")

if __name__ == "__main__":
    executar_client()