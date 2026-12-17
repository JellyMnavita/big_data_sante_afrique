# Credentials GCP (non versionnés)

1. Créez un projet GCP et activez **Cloud Storage** + **BigQuery**.
2. Créez un compte de service avec les rôles :
   - `roles/storage.objectAdmin`
   - `roles/bigquery.dataEditor`
   - `roles/bigquery.jobUser`
3. Téléchargez la clé JSON et placez-la ici sous le nom :

```
credentials/gcp-sa.json
```

4. Dans `.env` :

```
GOOGLE_APPLICATION_CREDENTIALS=./credentials/gcp-sa.json
GCP_PROJECT_ID=votre-projet
```

> Ce dossier est listé dans `.gitignore`. Ne committez jamais de clé.
