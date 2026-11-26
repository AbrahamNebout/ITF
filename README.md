# Waba Group Bank&Mobil -- Data Platform & Customer Churn Prediction

## 1. Présentation du projet

**Waba Group Bank&Mobil** est un projet de plateforme Data visant à
simuler, collecter, stocker, transformer et analyser des données
bancaires et Mobile Money.

L'objectif est de mettre en place une architecture Data permettant de
centraliser les données clients, de construire un Data Warehouse et de
développer un modèle de Machine Learning capable de prédire le risque de
désabonnement des clients (*Customer Churn*).

Le projet est organisé autour de deux grandes parties :

-   **Data Engineering :** génération de données fictives, stockage dans
    MinIO, ingestion et transformation des données vers PostgreSQL.
-   **Machine Learning :** exploitation des données pour entraîner un
    modèle prédictif et identifier les clients susceptibles de quitter
    les services de l'entreprise.

## 2. Architecture technique

  -----------------------------------------------------------------------
  Composant               Technologie             Rôle
  ----------------------- ----------------------- -----------------------
  Génération de données   Streamlit               Générer des données
                                                  clients fictives

  Stockage objet          MinIO                   Stocker les données
                                                  générées

  Data Warehouse          PostgreSQL              Centraliser les données
                                                  structurées

  Orchestration           Docker Compose          Déployer et gérer les
                                                  services

  ETL                     Python                  Extraire, transformer
                                                  et charger les données

  Machine Learning        Python / Scikit-learn   Prédire le churn des
                                                  clients

  Interface utilisateur   Streamlit               Visualiser les
                                                  prédictions
  -----------------------------------------------------------------------

## 3. Prérequis

Avant de démarrer le projet, assurez-vous d'avoir installé :

-   Docker Desktop
-   Docker Compose
-   Python 3.x
-   Git

## 4. Installation et démarrage

### Étape 1 : Cloner le projet

``` bash
git clone https://github.com/AbrahamNebout/ITF.git
cd Projet
```

### Étape 2 : Démarrer les services Docker

À la racine du projet, exécuter :

``` bash
docker compose up -d --build
```

Cette commande construit les images nécessaires et démarre les
différents services en arrière-plan.

### Étape 3 : Accéder aux interfaces

Une fois les conteneurs démarrés, les interfaces suivantes sont
disponibles :

  -----------------------------------------------------------------------------
  Service                 URL                           Description
  ----------------------- ----------------------------- -----------------------
  MinIO                   http://localhost:9001/login   Interface de stockage
                                                        des données

  Générateur de données   http://localhost:8501/login   Application de
                                                        génération des données
                                                        fictives
  -----------------------------------------------------------------------------

### Étape 4 : Générer les données

1.  Accéder au générateur de données via Streamlit.
2.  Générer les données fictives des clients bancaires et Mobile Money.
3.  Envoyer les données générées vers MinIO.
4.  Vérifier que les fichiers sont correctement stockés dans le bucket
    MinIO.

## 5. Configuration du Data Warehouse PostgreSQL

Le projet utilise PostgreSQL comme Data Warehouse pour centraliser les
données.

### Étape 1 : Accéder au conteneur PostgreSQL

``` bash
docker exec -it waba-postgres /bin/bash
```

### Étape 2 : Se connecter à PostgreSQL

``` bash
psql -U waba -d waba_dwh
```

### Étape 3 : Créer la table des pays

Cette table permet de référencer les différents pays dans lesquels Waba
Group Bank&Mobil opère.

``` sql
CREATE TABLE countries (
    id VARCHAR(2) PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);
```

### Étape 4 : Insérer les pays

``` sql
INSERT INTO countries (id, name) VALUES
    ('CI', 'Côte d''Ivoire'),
    ('SN', 'Sénégal'),
    ('ML', 'Mali'),
    ('BF', 'Burkina Faso'),
    ('GN', 'Guinée'),
    ('TG', 'Togo'),
    ('BJ', 'Bénin'),
    ('GH', 'Ghana');
```

### Vérifier les données

``` sql
SELECT * FROM countries;
```

## 6. Exécution du processus ETL

Une fois les données générées et envoyées vers MinIO, l'étape suivante
consiste à les charger dans le Data Warehouse.

À la racine du projet, exécuter :

``` bash
docker compose run etl
```

Ce processus permet de :

1.  Se connecter au stockage MinIO.
2.  Récupérer les fichiers de données générés.
3.  Extraire les données.
4.  Effectuer les transformations nécessaires.
5.  Charger les données dans PostgreSQL.

Le Data Warehouse est alors alimenté et prêt à être exploité pour les
analyses.

## 7. Tableau de bord et analyse des données

Après l'intégration des données, le projet permet d'exploiter les
informations clients à travers un tableau de bord analytique.

Ce tableau de bord permet notamment de suivre les indicateurs d'activité
des clients et d'identifier les comportements pouvant signaler un risque
de départ.

## 8. Prédiction du Customer Churn avec Machine Learning

Cette partie du projet consiste à développer un modèle de Machine
Learning capable de prédire si un client risque de quitter les services
de Waba Group Bank&Mobil.

### Étape 1 : Accéder au dossier Machine Learning

``` bash
cd ml
```

### Étape 2 : Créer un environnement virtuel Python

``` bash
python -m venv myenv
```

### Étape 3 : Activer l'environnement virtuel

Sous Windows avec Git Bash :

``` bash
source myenv/Scripts/activate
```

Sous Windows avec PowerShell :

``` powershell
.\myenv\Scripts\Activate.ps1
```

### Étape 4 : Installer les dépendances

``` bash
pip install -r requirements.txt
```

### Étape 5 : Lancer l'application de prédiction

``` bash
streamlit run app.py
```

L'interface Streamlit permet de renseigner les informations d'un client
et d'obtenir une prédiction de son risque de churn.

## 9. Scénarios de test -- Prédiction du churn

Trois profils clients sont proposés afin de tester le comportement du
modèle.

### Scénario 1 : Client actif

**Profil : Client avec une forte activité bancaire et Mobile Money.**

  Indicateur                               Valeur
  ----------------------------------- -----------
  Solde bancaire                        5 000 000
  Mobile Money                            500 000
  Transactions sur 30 jours                    45
  Dernière transaction                     1 jour
  Plaintes                                      0
  Connexions à l'application mobile            30
  Évolution de l'activité                   +30 %

**Résultat attendu :** Faible risque de churn.

### Scénario 2 : Client en baisse d'activité

**Profil : Client présentant une diminution de son utilisation des
services.**

  Indicateur                              Valeur
  ----------------------------------- ----------
  Solde bancaire                         500 000
  Mobile Money                            50 000
  Transactions sur 30 jours                    8
  Dernière transaction                  35 jours
  Plaintes                                     2
  Connexions à l'application mobile            5
  Évolution de l'activité                  -30 %

**Résultat attendu :** Risque de churn modéré à élevé.

### Scénario 3 : Client inactif

**Profil : Client présentant plusieurs signaux de désengagement.**

  Indicateur                               Valeur
  ----------------------------------- -----------
  Solde bancaire                           50 000
  Mobile Money                              5 000
  Transactions sur 30 jours                     1
  Dernière transaction                  120 jours
  Plaintes                                      5
  Plaintes non résolues                         3
  Connexions à l'application mobile             0
  Évolution de l'activité                   -80 %

**Résultat attendu :** Risque de churn élevé.

*Remarque : les résultats indiqués sont des attentes métier pour les
scénarios de test. Les prédictions réelles dépendent du modèle entraîné
et de ses performances.*

## 10. Arrêt des services

Pour arrêter les conteneurs et supprimer les volumes Docker associés :

``` bash
docker compose down -v
```

**Attention :** l'option `-v` supprime également les volumes associés
aux services. Les données persistantes stockées dans ces volumes peuvent
être perdues.

Pour simplement arrêter les services sans supprimer les volumes :

``` bash
docker compose down
```

## 11. Workflow global du projet

Le processus complet suit le workflow suivant :

``` text
        GENERATION DES DONNEES
                 |
                 v
          APPLICATION STREAMLIT
                 |
                 v
             STOCKAGE
               MINIO
                 |
                 v
           PROCESSUS ETL
                 |
                 v
          DATA WAREHOUSE
             POSTGRESQL
                 |
          +------+------+
          |             |
          v             v
    TABLEAU DE BORD   MACHINE LEARNING
      ANALYTIQUE       CHURN MODEL
          |             |
          v             v
     KPI & ANALYSES   PREDICTIONS
          |             |
          +------+------+
                 |
                 v
        AIDE A LA DECISION
```

## 12. Objectifs finaux

À travers ce projet, Waba Group Bank&Mobil vise à :

-   Mettre en place une architecture Data moderne et évolutive.
-   Automatiser l'intégration des données bancaires et Mobile Money.
-   Centraliser les données dans un Data Warehouse.
-   Suivre les indicateurs clés de performance à travers des tableaux de
    bord.
-   Anticiper le départ des clients grâce au Machine Learning.
-   Faciliter la prise de décision à partir des données.

------------------------------------------------------------------------

**Waba Group Bank&Mobil**\
*Turning Data into Decisions.*
