# Configurazione
- Collegamento db postgre:
    creare un file .env e copiare al suo interno il contenuto di **.env.example**, successivamente assegnare i valori alle variabili al suo interno
- Nel file .env è necessario inserire una chiave di unsplash per la creazione delle immagini dei vari eventi durante il seed del db. Si puo ottenere su [Unsplash](https://unsplash.com/oauth/applications).



# Esecuzione

### Da python
- Installazione librerie:

    `pip install -r requirements.txt` 
- Applica Migrazione al db (dopo aver un istanza di postgresql attiva (locale/cloud) basta che sia configurato correttamente il file .env.local)

    `python manage.py migrate` 

- Run del server django 

    `python mange.py runserver` 

### Tramite Docker
- Build delle immagini

    `docker compose up --build`
- Run dei container dopo aver buildato le immagini

    `docker comose up -d`
