# MovieLens Recommender API

## System rekomendacji filmów
Projekt został stworzony z wykorzystaniem danych MovieLens 25M, które zostały wgrane do bazy PostgreSQL. Na podstawie danych został stworzony model ALS, którego zadaniem jest rekomendacja filmów dla wybranego użytkownika w bazie danych. Aplikacja została stworzona z wykorzystaniem FastAPI, które pobiera dane z bazy wykorzystując zapytania SQL oraz bibliotekę Pythona SQLAlchemy. Zostały dodane także testy endpointów, które potwierdzają działanie aplikacji.

## Źródło danych:
MovieLens 25M, udostępniony przez GroupLens Research - University of Minnesota:
- 25 milionów ocen
- 62 tysiące filmów
- 162 tysiące użytkowników
- 1 milion tagów
- 15 milionów ocen relevance
https://grouplens.org/datasets/movielens/25m/

> F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1–19:19. <https://doi.org/10.1145/2827872>

## Użyte technologie
- Python 3.12
- FastAPI (async)
- PostgreSQL 16
- SQLAlchemy
- implicit (ALS)
- Docker + Docker Compose
- uv
- pytest

## Baza danych

W projekcie jako silnik bazy danych został wykorzystany PostgreSQL. Schemat utworzonej bazy danych wygląda tak jak na poniższym zdjęciu.

![Diagram schematu bazy danych](/sql/movielens_database_schema_diagram.png)

Schemat został stworzony przy pomocy workbencha (tabela rating zmienna rating powinna mieć typ NUMERIC(2, 1) oraz tabela genome_score zmienna relevance powinna mieć typ NUMERIC(4, 3)).

### Ładowanie danych

Najpierw trzeba uruchomić kontener dockera (zdefiniowany w pliku "compose.yaml") za pomocą komendy:

```bash
docker compose up -d
```

Wyłączyć kontener dockera z zachowaniem danych można komendą:

```bash
docker compose down
```

Można także wyłączyć i wyczyścić kontener z danych przy pomocy komendy:

```bash
docker compose down -v
```

Dane w projekcie zostały od razu załadowane do kontenera dockera za pomocą pliku "/scripts/etl.sh". Plik ten został wywołany dzięki programowi "git-bash.exe" poniższą komendą:

```bash
bash scripts/etl.sh
```
Po wykonaniu skryptu zostanie utworzony schemat bazy danych oraz dane zostaną wgrane do bazy danych.

### Przykładowe zapytania SQL

Przykładowe zapytania SQL zostały stworzone i zapisane w plikach: **/sql/analytics/01_verification.sql** oraz **/sql/analytics/02_analytics.sql**. Możliwe jest ich przetestowanie po podłączeniu pgAdmina4 do bazy danych w Dockerze.

### Pliki SQL:

1. **/sql/schema.sql** - schemat bazy danych
2. **/sql/analytics/01_verification.sql** - zapytania SQL
3. **/sql/analytics/02_analytics.sql** - zapytania SQL

## Model ALS (Anaconda)

W projekcie został wykorzystany program Jupyter Anacondy do stworzenia modelu ALS. Stworzony model pozwala na polecenie użytkownikowi filmów na podstawie danych treningowych.

### Tworzenie środowiska Anacondy

1\. Stworzenie środowiska

```bash
conda create -n movielens-ml python=3.12 ipykernel -y
```

2\. Aktywacja środowiska

```bash
conda activate movielens-ml
```

3\. Instalacja potrzebnych bibliotek

```bash
conda install -c conda-forge pandas scipy scikit-learn joblib implicit sqlalchemy psycopg2 python-dotenv pyarrow ipywidgets -y
```

4\. Rejestracja kernela

```bash
python -m ipykernel install --prefix="<reszta ścieżki do anacondy>\anaconda3" --name movielens-ml --display-name "Python (movielens-ml)"
```

### Pliki ML (Machine Learning):

1. **/notebooks/00_prepare_data.ipynb** - wydobycie danych z bazy (SQLAlchemy), podział danych na treningowe i testowe oraz zapisanie ich do osobnych lekkich plików typu .parquet (pyarrow). 
2. **/notebooks/01_train.ipynb** - trening modelu ALS z wykorzystaniem biblioteki implicit oraz stworzenie i zapisanie ważnych plików do odpalenia modelu:
    - Mapowanie id użytkowników i filmów: **mappings.joblib**
    - Macierz csr: **train_matrix_csr.npz**
    - Model ALS: **model_als.npz**
3. **/notebooks/02_test.ipynb** - testowanie modelu ALS i porównanie jego skuteczności ze zwykłym poleceniem użytkownikowi filmu, którego nie widział z listy top 100 filmów (jeśli wszystkie obejrzał to nie poleci mu żadnego, a jeśli obejrzał ponad 90 z nich to poleci mu mniej niż 10 filmów).

### Porównanie wyników modelu ALS z listą top 100 popularnych filmów

Mimo, że wyniki nie wyglądają na wysokie to model notuje lepsze wyniki niż w przypadku zwykłego polecenia użytkownikowi popularnego filmu. Dla modelu rekomendacyjnego wyniki są dość dobre.

| Metryka | Popularne filmy top 100 | Model ALS | Poprawa |
| :--- | :--- | :--- | :--- |
| Precision 10 | 0.065695 | 0.103887 | +58% |
| Recall 10 | 0.052439 | 0.090410 | +72% |
| NDCG 10 | 0.205362 | 0.297848 | +45% |
| MAP 10 | 0.022884 | 0.038840 | +70% |


## FastAPI

Framework FastAPI pozwala na stworzenie interfejsu do zarządzania danymi oraz pozwala na łatwe wykorzystanie wytrenowanego modelu w połączeniu z bazą danych. Za pomocą stworzonych endpointów można dokonać określonych rzeczy.

### Przygotowanie środowiska

1\. Instalacja narzędzia uv

```bash
pip install uv
```
2\. Stworzenie projektu uv

```bash
uv init
```

3\. Instalacja zależności i synchronizacja

```bash
uv sync
```

4\. Instalacja potrzebnych bibliotek
```bash
uv add fastapi "uvicorn[standard]" "sqlalchemy[asyncio]" asyncpg pydantic-settings joblib scipy numpy implicit
```

5\. Instalacja bibliotek do testów
```bash
uv add --dev ruff mypy pytest pytest-asyncio httpx
```

### Endpointy

1. **/app/api/health.py** - prosty endpoint do przetestowania działania aplikacji
2. **/app/api/movie.py** - endpoint pozwala na zwrócenie filmu z bazy o określonym ID
3. **/app/api/movies.py** - endpoint zwraca filmy o podanej kategorii, o określonym roku oraz podanej ilości filmów jaka ma zostać zwrócona.
4. **/app/api/recommendations.py** - endpoint, który wykorzystuje wytrenowany model ALS. Dla podanego użytkownika zwraca polecone filmy przez model w ilości 1-100.
5. **/app/api/top_movies.py** - endpoint zwraca 1-100 najpopularniejszych filmów.

### Inne pliki w FastAPI

1. **/app/main.py** - główny plik FastAPI. W projekcie służy głównie do podłączenia endpointów do rutera.
2. **/app/config.py** - pobranie danych z pliku .env (danych do bazy i ścieżek plików potrzebnych do rekomendacji).
3. **/app/db.py** - połączenie aplikacji z bazą danych z użyciem SQLAlchemy.
4. **/app/ml.py** - ładowanie modelu i innych plików do aplikacji.

### Uruchomienie lokalnego serwera aplikacji

Poniższa komenda uruchamia stworzoną aplikację.

```bash
uv run uvicorn app.main:app --reload
```

Pod adresem http://127.0.0.1:8000/docs# można przetestować działanie aplikacji.

## Testowanie endpointów

Stworzone endpointy warto przetestować pod względem ich poprawnego działania oraz potencjalnych błędów. Stworzone testy można uruchomić za pomocą poniższej komendy.

```bash
uv run pytest
```

lub

```bash
uv run pytest -v
```

Uruchomienie tej komendy uruchomi wszystkie testy stworzone w **test_api.py** i zwróci ile testów przeszło, a ile zwróciło błędów.

## Docker

Docker umożliwia uruchomienie aplikacji w kontenerze. Można tam umieścić bazę danych, przydatne pliki czy aplikację. W kontenerze można uruchomić bazę danych oraz aplikację (można zmienić porty, aby były inne niż lokalne). Plik **compose.yaml** pozwala na ustawienie odpowiednich zależności bazy danych, aplikacji i innych plików. Zadaniem **Dockerfile** jest skopiowanie odpowiednich rzeczy do kontenera dockera  lub ich zainstalowanie.

Komenda do uruchomienia kontenerów dockera:

```bash
docker compose up -d
```

Komenda do wyłączenia kontenerów dockera:

```bash
docker compose down
```

lub wyłączenie kontenera dockera wraz z usunięciem wszystkiego co się w nim znajduje:

```bash
docker compose down -v
```

Jeśli zostały stworzone pliki: **compose.yaml** oraz **Dockerfile** (warto także **.dockerignore** - docker nie wrzuca do kontenera plików i folderów, które są tam podane) zostanie zbudowany obraz, a na jego podstawie kontener (uruchamiają się komendy z **Dockerfile**):

```bash
docker compose up --build -d
```

Jeśli wszystko przeszło pomyślnie można ponownie uruchomić kontener. Warto także zmienić porty kontenera, aby nie dochodziło do konfliktu z portami używanymi lokalnie, np. w bazie danych 5432 na 5433 oraz w FastAPI z 8000 na 8002 (wtedy aplikacja będzie uruchamiać się pod adresem: http://127.0.0.1:8002/docs#).
