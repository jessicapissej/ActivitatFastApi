**PRÀCTICA AVALUABLE: API RESTful AMB FASTAPI I CLIENT D'ANÀLISI VISUAL**

*Desenvolupament d'un Servei Web CRUD en Python i Consum amb Pandas / Matplotlib*

# **1\. Objectius i Introducció**

Aquesta activitat pràctica té com a objectiu consolidar els coneixements de l'alumnat en el disseny, implementació i consum de serveis web RESTful mitjançant la tecnologia **FastAPI** i la validació estricta de dades amb **Pydantic**. L'estudiant haurà de crear un servei web complet amb operacions CRUD i posteriorment desenvolupar un programa client independent per analitzar i graficar les dades.

* Comprendre l'arquitectura Client-Servidor i el protocol HTTP en entorns distributed.  
* Dissenyar rutes RESTful estàndard utilitzant els mètodes GET, POST, PUT/PATCH i DELETE.  
* Validar paràmetres d'entrada i estructures de dades JSON mitjançant Pydantic.  
* Consumir l'API des d'un client Python autònom utilitzant requests, Pandas i Matplotlib.

# **2\. Requisits Tècnics del Servidor FastAPI**

El servidor web s'ha d'implementar en un arxiu anomenat **main.py** o **app.py** i ha de complir les següents especificacions tècniques obligatòries:

* **Dataset / Font de Dades:** Es pot utilitzar el dataset titanic3.csv o cercar un conjunt de dades propi (CSV, JSON, SQLite…) amb un mínim de 100 registres i 5 columnes de diferents tipus de dades.  
* **Endpoint GET / (Informació General):** Retorna un missatge de benvinguda, el nombre total de registres carregats i l'enllaç a la documentació Swagger (/docs).  
* **Endpoint GET /elements (Lectura amb Filtres i Paginació):** Permet consultar la llista de registres suportant paràmetres de cerca, filtratge per atributs i paginació obligatòria (skip i limit).  
* **Endpoint GET /elements/{id} (Detall per Clau Primària):** Retorna la informació d'un registre concret. Retorna codi d'error HTTP 404 Not Found si l'element no existeix.  
* **Endpoint POST /elements (Creació):** Afegeix un nou registre validat mitjançant un esquema Pydantic BaseModel amb restriccions de tipus i rangs. Retorna HTTP 201 Created.  
* **Endpoint DELETE /elements/{id} (Eliminació):** Elimina el registre corresponent a l'ID especificat. Retorna HTTP 200 OK o HTTP 404 Not Found segons es trobi o no el registre.

# **3\. Requisits del Client Python i Analítica Visual**

El programa client s'ha de desenvolupar en un script independent (**client.py**) o en un Jupyter Notebook (**client.ipynb**) que realitzi les següents tasques automatitzades:

* **Paginació Automàtica:** Descarregar la totalitat del dataset realitzant peticions paginades successives al servidor FastAPI fins a completar tots els registres.  
* **Estructuració amb Pandas:** Convertir la resposta JSON en un DataFrame de Pandas, netejar valors nuls i realitzar almenys una agrupació o agregació estadística rellevant.  
* **Visualització amb Matplotlib:** Generar un panell visual amb almenys dos gràfics (per exemple, gràfic de barres agrupades i histograma o boxplot) i desar-lo com a imatge PNG.  
* **Proves de Creació i Eliminació:** Executar una petició POST per crear un registre de prova i una petició DELETE posterior per validar el correcte funcionament del sistema CRUD.

# **4\. Rúbrica d'Avaluació i Ponderació (Total 100%)**

L'avaluació de la pràctica es basarà en la següent rúbrica de qualificació detallada:

| Criteri d'Avaluació | Descripció i Indicadors d'Assoliment | Ponderació |
| :---- | :---- | :---: |
| Arquitectura del Servidor FastAPI | Estructura correcta de l'aplicació, organització del codi, execució sense errors i configuració adequada del servidor. | **20%** |
| Validació Pydantic i Sistema CRUD | Implementació completa dels endpoints GET, POST i DELETE amb validació de tipus i gestió d'errors HTTP (404, 422). | **30%** |
| Client Python i Paginació | Descàrrega de dades via requests amb paginació automàtica, estructuració en Pandas i absència de fallades de connexió. | **25%** |
| Visualització Visual amb Matplotlib | Generació del panell amb almenys 2 gràfics ben etiquetats (títols, eixos, llegenda) i exportació correcta a PNG. | **25%** |

# **5\. Lliurament**

L'activitat s'ha de lliurar en un enllaç al repositori GitHub de l'alumne/a abans de la data límit establerta al Moodle. Com a mesura de verificació d'autoria, es realitzarà una breu defensa pràctica individual on l'estudiant haurà d'explicar el funcionament del codi desenvolupat.
