# CSV → Google Cloud SQL for PostgreSQL (Flask)

Lihtne veebirakendus, mis lubab CSV üles laadida, loob PostgreSQL-is uue tabeli ja impordib andmed `COPY` abil.
Veerupäised normaliseeritakse ning tabeli veerutüübid on vaikimisi `TEXT`.

## Kiire start (kohalikult)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Sea keskkonnamuutujad (vajadusel kohenda)
export PGHOST=127.0.0.1
export PGPORT=5432
export PGDATABASE=postgres
export PGUSER=postgres
export PGPASSWORD=postgres
export PGSSLMODE=disable
export FLASK_SECRET_KEY=dev-key

python app.py
# Ava: http://localhost:8080
```

## Docker

```bash
docker build -t csv-pg-uploader:local .
docker run --rm -p 8080:8080 \
  -e PGHOST=127.0.0.1 -e PGPORT=5432 -e PGDATABASE=postgres \
  -e PGUSER=postgres -e PGPASSWORD=postgres -e PGSSLMODE=disable \
  -e FLASK_SECRET_KEY=dev-key \
  csv-pg-uploader:local
```

## Deploy Google Cloud Run'i

1. **Cloud SQL instants** (PostgreSQL) peab olema olemas.
2. Luba projektis **Cloud Run**, **Artifact Registry**, **Cloud Build**.
3. (Soovitus) Loo **Artifact Registry** repo (või kasuta vaikimisi).

### Build & push
```bash
gcloud auth configure-docker
gcloud builds submit --tag gcr.io/$GOOGLE_CLOUD_PROJECT/csv-pg-uploader:latest
```

### Deploy Cloud Run'i (ühendatud Cloud SQL-iga)

**Variant A: Unix socket /cloudsql** (lihtne ja turvaline)
```bash
export INSTANCE_CONNECTION_NAME=PROJECT:REGION:INSTANCE

gcloud run deploy csv-pg-uploader \
  --image gcr.io/$GOOGLE_CLOUD_PROJECT/csv-pg-uploader:latest \
  --platform managed \
  --region REGION \
  --allow-unauthenticated \
  --add-cloudsql-instances $INSTANCE_CONNECTION_NAME \
  --set-env-vars PGHOST=/cloudsql/$INSTANCE_CONNECTION_NAME,PGPORT=5432,PGDATABASE=postgres,PGUSER=postgres,PGPASSWORD=use-secret,PGSSLMODE=require,FLASK_SECRET_KEY=change-me
```

> NB! PGPASSWORD jaoks soovitame kasutada **Secret Manager**'it ja siduda see Cloud Run teenusesse (`--set-secrets` flag).

**Variant B: Public IP** (vajab IP lubamist/SSL-i):
```bash
gcloud run deploy csv-pg-uploader \
  --image gcr.io/$GOOGLE_CLOUD_PROJECT/csv-pg-uploader:latest \
  --platform managed \
  --region REGION \
  --allow-unauthenticated \
  --set-env-vars PGHOST=PUBLIC_IP,PGPORT=5432,PGDATABASE=postgres,PGUSER=postgres,PGPASSWORD=use-secret,PGSSLMODE=require,FLASK_SECRET_KEY=change-me
```

## Turvalisus & märkused
- Impordib kõik veerud `TEXT`-iks. Kui vajad tüübituvastust, lisa see `CREATE TABLE` sammu enne impordi käivitamist.
- Suurte failide korral kasuta Cloud Run'i suuremaid request limite (e.g. `--memory`, `--timeout`).
- Andmebaasi parool hoia **Secret Manageris** ja edasta `--set-secrets` abil.
- Kui soovid olemasolevat tabelit üle kirjutada, lisa rakendusse vastav valik ja enne importi `DROP TABLE IF EXISTS`.
