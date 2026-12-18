# Fiche de cadrage — Télécom Afrique

**Projet** : Capstone Big Data & Data Engineering — UPC FASI Master 2026  
**Domaine groupe** : **TÉLÉCOM**  
**Dataset** : Indicateurs ICT Banque mondiale (+ KPIs marché) — **hors NYC Taxi**

## Groupe

| Matricule | Nom | Postnom | Prénom |
|-----------|-----|---------|--------|
| SI023922 | ISAMBO | ELIKA | LOUIS |
| SI013522 | LUKALI | BUKASA | DANIEL |
| SI004022 | MAWEJA | NAVITA | JELLY |

---

## 1. Problématique métier

Les opérateurs et régulateurs en RDC ont besoin d’une **vue décisionnelle** sur la pénétration mobile, l’accès Internet et les écarts de marché par rapport aux pays pairs africains, pour prioriser couverture réseau et offres data.

**Question centrale**  
> Comment industrialiser les indicateurs télécom ouverts (Banque mondiale / marché) en plateforme Modern Data Stack pour éclairer les décisions d’investissement numérique en RDC ?

---

## 2. KPIs cibles

| ID | KPI | Type |
|----|-----|------|
| KPI-1 | Abonnements mobiles / 100 hab. (évolution) | Temporel |
| KPI-2 | % population Internet par pays | Catégoriel |
| KPI-3 | ARPU / broadband — comparaison marché | Catégoriel |
| KPI-4 | RDC vs pairs régionaux | Comparatif |
| KPI-5 | Écart mobile − Internet (opportunité data) | Dérivé |

---

## 3. Jeu de données

- **Sources** : API World Bank ICT (`IT.CEL.SETS.P2`, `IT.NET.USER.ZS`, `IT.NET.BBND.P2`) + séries marché  
- **Volume** : milliers de lignes (pays × mois), dimension temporelle + catégorielle  
- **Grain** : pays × mois (`report_date`)  
- **Focus** : Afrique, flag RDC (`COD`)

---

## 4. Architecture

```
World Bank / marché → Kestra → Parquet GCS (Bronze)
                              → BigQuery raw (partition + cluster)
                              → dbt staging / dims / fact_telecom_monthly
                              → Streamlit
```

---

## 5. Stack

Terraform · Docker/Kestra · GCS · BigQuery · dbt · Streamlit
