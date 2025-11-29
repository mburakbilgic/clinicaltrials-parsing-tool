# Clinical Trials Parsing Tool & API

> A small Parser API project that fetches **clinical trial data** from ClinicalTrials.gov (OAS v2 API), normalizes it, and stores it in **MongoDB**. 
 
> Project provides an update mechanism based on `lastUpdatePostDateStruct.date` and exposes a **FastAPI** backend.

---

## Table of Contents

- [English](#english)
  - [Project Overview](#project-overview)
  - [Features](#features)
  - [Architecture](#architecture)
  - [Data Model](#data-model)
  - [Requirements](#requirements)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Update & Sync Logic](#update--sync-logic)
  - [API Endpoints](#api-endpoints)
  - [Logging](#logging)
  - [Project Structure](#project-structure)
- [Türkçe](#türkçe)
  - [Proje Özeti](#proje-özeti)
  - [Özellikler](#özellikler)
  - [Mimari](#mimari)
  - [Veri Modeli](#veri-modeli)
  - [Gereksinimler](#gereksinimler)
  - [Kurulum](#kurulum)
  - [Konfigürasyon](#konfigürasyon)
  - [Güncelleme & Senkronizasyon Mantığı](#güncelleme--senkronizasyon-mantığı)
  - [API Uç Noktaları](#api-uç-noktaları)
  - [Loglama](#loglama)
  - [Proje Dizini](#proje-dizini)

---

## English

### Project Overview

This project is an **Parser** and **REST API** service for ClinicalTrials.gov data.

- It uses the official **ClinicalTrials.gov OAS v2 API** (OpenAPI-based).
- Fetches **cancer** clinical trials that are currently **RECRUITING**.
- Maps the complex nested CTG JSON into a **flat document**.
- Stores and maintains data in a **MongoDB** collection.
- Provides a **FastAPI** endpoint to trigger database updates.

The main goal is to have a **clean, queryable clinical trial dataset** (e.g., for oncology chatbots, recommendation systems, or analytics).

---

### Features

- **Incremental updates** using `lastUpdatePostDateStruct.date`
- **Automatic cleanup** of trials that are no longer `RECRUITING`
- **MongoDB** backend (`clinical_trials` database / `clinical_trials` collection)
- **Config-driven** CT API URL using `ctg-oas-v2.yaml`
- **FastAPI** router and endpoints
- Centralized **logging** to timestamped log files

---

### Architecture

High-level components:

- `src/__init__.py`
  - Global paths (config, data, logs)
  - MongoDB client and collection
  - Logging configuration
  - Load CTG OpenAPI spec (`ctg-oas-v2.yaml`)
  - CT API health checks (`/version`, `/studies`)
- `src/worker/worker_main.py`
  - `func_get_clinicaltrials()` – calls the ClinicalTrials.gov API
  - `func_fillna_studies()` – normalizes / fills missing fields in raw JSON
  - `func_mapping_clinicaltrials()` – maps nested CTG JSON → flat `clinical_trials` documents
  - `func_update_db()` – update / insert / delete logic against MongoDB
- `src/controller/controller_clinicaltrials.py`
  - FastAPI router
  - `PUT /api/v2/update_studies` endpoint that calls `WorkerMain.func_update_db()`

---

### Data Model

The worker maps CTG `studies` into a flat structure similar to:

```json
{
  "nct_id": "NCT01234567",
  "brief_title": "...",
  "official_title": "...",
  "status_verified_date": "2023-11-01",
  "overall_status": "RECRUITING",
  "last_update_date": "2023-11-18",
  "last_update_type": "ACTUAL",
  "brief_summary": "...",
  "detailed_description": "...",
  "conditions": ["Cancer", "Lung Cancer"],
  "study_type": "Interventional",
  "eligibility_criteria": "..."
}
```

These fields are derived mainly from:

- `protocolSection.identificationModule`
- `protocolSection.statusModule`
- `protocolSection.descriptionModule`
- `protocolSection.conditionsModule`
- `protocolSection.designModule`
- `protocolSection.eligibilityModule`

---

### Requirements

- **Python** 3.10+
- **MongoDB** Community Edition (local or remote)
- **pip** and **virtualenv** (or `python -m venv`)
- Network access to the **ClinicalTrials.gov** API

See `HELP.md` for detailed installation steps.

---

### Installation

1. Clone this repository:

   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

3. Activate the environment:

   - Windows (cmd):

     ```bat
     venv\Scriptsctivate
     ```

   - Linux / macOS:

     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Make sure MongoDB is running on `localhost:27017`.

---

### Configuration

ClinicalTrials.gov OpenAPI configuration is stored in:

```text
system_docs/config/ctg-oas-v2.yaml
```

`src/__init__.py` reads this file, creates a `FastAPI` `OpenAPI` object, and extracts the first `servers[0].url` as the **base CT API URL**.

The project also creates:

- `system_docs/logs/` – log files (`logs_YYYYMMDD.log`)
- `system_docs/data/` – any local data files (if needed)

---

### Update & Sync Logic

The core logic lives in `WorkerMain.func_update_db()`:

1. `func_mapping_clinicaltrials()` calls the CTG API to get **RECRUITING** cancer studies and maps them into flat documents.
2. For each trial:
   - Read `nct_id`
   - Parse `last_update_date` (from `lastUpdatePostDateStruct.date`)
   - Look up existing document in MongoDB by `nct_id`
3. Update rules:
   - **If no existing document**: insert new trial.
   - **If existing has no valid `last_update_date`**: replace with new trial.
   - **If new `last_update_date` > existing `last_update_date`**:
     - Replace existing document with the new trial.
   - Else: skip (no change).
4. After processing all trials:
   - Collect all `nct_id`s from the latest API response (`overall_status == "RECRUITING"`).
   - Delete any documents in MongoDB where:
     - `overall_status == "RECRUITING"` and
     - `nct_id` is **not** in the latest list.  
   - This ensures that trials which are no longer `RECRUITING` are removed from the collection.

A summary (`inserted`, `updated`, `skipped`, `deleted`, `missing_dates`, `total_fetched`) is logged at the end.

---

### API Endpoints

Current main endpoint (in `src/controller/controller_clinicaltrials.py`):

- `PUT /api/v2/update_nct`
  - Triggers `WorkerMain.func_update_db()`
  - Returns a JSON summary of the update operation.
  - Example response:

    ```json
    {
      "status": "ok",
      "summary": {
        "inserted": 10,
        "updated": 50,
        "skipped": 120,
        "missing_dates": 2,
        "deleted": 5,
        "total_fetched": 187,
        "current_nct_ids_count": 187
      }
    }
    ```

You can extend the project with additional `GET` endpoints to query trials (e.g., by `nct_id`, condition, phase, etc.).

---

### Logging

Logging is configured in `src/__init__.py`:

- Logger name: `clinicaltrials_etl`
- Log file: `system_docs/logs/logs_YYYYMMDD.log`
- Typical log messages:
  - CT API health checks (`/version`, `/studies`)
  - Update summary:
    - `[INSERT] NCTxxxxxx inserted ...`
    - `[UPDATE] NCTxxxxxx updated ...`
    - `[SKIP] NCTxxxxxx not updated ...`
    - `[DELETE] Removed X recruiting trials not present in latest API response`

This makes it easy to track Parser runs and debug issues.

---

### Project Structure

Example structure (simplified):

```text
.
├─ src/
│  ├─ __init__.py
│  ├─ worker/
│  │  └─ worker_main.py
│  └─ controller/
│     └─ controller_clinicaltrials.py
│
├─ system_docs/
│  ├─ config/
│  │  └─ ctg-oas-v2.yaml
│  ├─ data/
│  └─ logs/
│     └─ logs_YYYYMMDD.log
│
├─ helper_docs/
│  ├─ HELP.md
│  ├─ README.md (this file)
│  └─ requirements.xt
```

---

## Türkçe

### Proje Özeti

Bu proje, ClinicalTrials.gov verisini çeken bir **Parser** ve **REST API** servisidir.

- Resmi **ClinicalTrials.gov OAS v2 API**’sini kullanır.
- **Kanser** ve **RECRUITING** durumundaki klinik araştırmaları çeker.
- Karmaşık, iç içe geçmiş CTG JSON yapısını **düz (flat)** bir dokümana dönüştürür.
- Verileri **MongoDB** içine yazar ve güncel tutar.
- Veritabanı güncellemesini tetiklemek için bir **FastAPI** endpoint’i sunar.

Amaç, daha sonra farklı uygulamalarda (onkoloji chatbot’u, öneri sistemleri, analitik uygulamalar vb.) kullanılabilecek, **temiz ve sorgulanabilir** bir klinik deneme datası oluşturmaktır.

---

### Özellikler

- `lastUpdatePostDateStruct.date` alanına göre **artımlı güncelleme**
- Artık **RECRUITING olmayan** denemelerin otomatik temizlenmesi
- **MongoDB** arka uç ( `clinical_trials` veritabanı / `clinical_trials` collection)
- `ctg-oas-v2.yaml` ile **konfigürasyon tabanlı** CT API URL yönetimi
- **FastAPI** router ve endpoint’ler
- Tek noktadan **loglama** ve detaylı Parser özetleri

---

### Mimari

Yüksek seviye bileşenler:

- `src/__init__.py`
  - Yol (path) ayarları (config, data, logs)
  - MongoDB client ve collection
  - Log konfigürasyonu
  - CTG OpenAPI dosyasını (`ctg-oas-v2.yaml`) yükler
  - CT API sağlık kontrolleri (`/version`, `/studies`)
- `src/worker/worker_main.py`
  - `func_get_clinicaltrials()` – ClinicalTrials.gov API çağrısı
  - `func_fillna_studies()` – ham JSON içindeki eksik alanları normalize eder / doldurur
  - `func_mapping_clinicaltrials()` – iç içe CTG JSON → düz `clinical_trials` dokümanları
  - `func_update_db()` – MongoDB üzerinde insert / update / delete logiği
- `src/controller/controller_clinicaltrials.py`
  - FastAPI router
  - `PUT /api/v2/update_nct` endpoint’i ile `WorkerMain.func_update_db()` çağrılır

---

### Veri Modeli

Worker, CTG `studies` listesini aşağıdaki gibi düz bir yapıya çevirir:

```json
{
  "nct_id": "NCT01234567",
  "brief_title": "...",
  "official_title": "...",
  "status_verified_date": "2023-11-01",
  "overall_status": "RECRUITING",
  "last_update_date": "2023-11-18",
  "last_update_type": "ACTUAL",
  "brief_summary": "...",
  "detailed_description": "...",
  "conditions": ["Cancer", "Lung Cancer"],
  "study_type": "Interventional",
  "eligibility_criteria": "..."
}
```

Bu alanlar ağırlıklı olarak şu CTG modüllerinden gelir:

- `protocolSection.identificationModule`
- `protocolSection.statusModule`
- `protocolSection.descriptionModule`
- `protocolSection.conditionsModule`
- `protocolSection.designModule`
- `protocolSection.eligibilityModule`

---

### Gereksinimler

- **Python** 3.10+
- **MongoDB** Community Edition (lokal veya uzak)
- **pip** ve **virtualenv** (veya `python -m venv`)
- **ClinicalTrials.gov** API’sine ağ erişimi

Detaylı kurulum adımları için `HELP.md` dosyasına bakabilirsiniz.

---

### Kurulum

1. Depoyu klonla:

   ```bash
   git clone https://github.com/<kullanıcı-adı>/<repo-adı>.git
   cd <repo-adı>
   ```

2. Sanal ortam oluştur:

   ```bash
   python -m venv venv
   ```

3. Sanal ortamı aktifleştir:

   - Windows (cmd):

     ```bat
     venv\Scriptsctivate
     ```

   - Linux / macOS:

     ```bash
     source venv/bin/activate
     ```

4. Bağımlılıkları kur:

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. MongoDB’nin `localhost:27017` üzerinde çalıştığından emin ol.

---

### Konfigürasyon

ClinicalTrials.gov OpenAPI konfigürasyonu:

```text
system_docs/config/ctg-oas-v2.yaml
```

`src/__init__.py` bu dosyayı okur, bir `OpenAPI` objesi oluşturur ve `servers[0].url` üzerinden **CT API base URL**’ini çıkartır.

Proje ayrıca şu klasörleri de oluşturur:

- `system_docs/logs/` – log dosyaları (`logs_YYYYMMDD_HHMMSS.log`)
- `system_docs/data/` – ihtiyaç olursa lokal veri dosyaları

---

### Güncelleme & Senkronizasyon Mantığı

Merkezdeki fonksiyon: `WorkerMain.func_update_db()`.

1. `func_mapping_clinicaltrials()` fonksiyonu CTG API’den **RECRUITING** durumundaki kanser denemelerini çeker ve düz dokümanlara map eder.
2. Her deneme için:
   - `nct_id` okunur.
   - `last_update_date` (CTG alanı: `lastUpdatePostDateStruct.date`) parse edilir.
   - MongoDB’de `nct_id` ile eşleşen kayıt aranır.
3. Güncelleme kuralları:
   - **Eğer kayıt yoksa**: yeni trial insert edilir.
   - **Eğer mevcut kaydın geçerli bir `last_update_date` değeri yoksa**: kayıt tamamen yenisiyle değiştirilir.
   - **Eğer yeni `last_update_date` > mevcut `last_update_date`** ise:
     - Mevcut doküman tamamen yeni trial ile değiştirilir.
   - Aksi halde: hiçbir değişiklik yapılmaz (skip).
4. Tüm denemeler işlendiğinde:
   - Son API çağrısından gelen tüm RECRUITING denemelerin `nct_id` set’i tutulur.
   - MongoDB’de:
     - `overall_status == "RECRUITING"` olup
     - `nct_id` yeni listede **olmayan** kayıtlar silinir.  
   - Böylece artık RECRUITING olmayan denemeler koleksiyondan temizlenmiş olur.

Fonksiyonun sonunda `inserted`, `updated`, `skipped`, `deleted`, `missing_dates`, `total_fetched` gibi alanlardan oluşan bir özet loglanır.

---

### API Uç Noktaları

Şu anda ana endpoint (`src/controller/controller_clinicaltrials.py`):

- `PUT /api/v2/update_nct`
  - `WorkerMain.func_update_db()` fonksiyonunu tetikler.
  - Güncelleme özetini JSON olarak döner.
  - Örnek cevap:

    ```json
    {
      "status": "ok",
      "summary": {
        "inserted": 10,
        "updated": 50,
        "skipped": 120,
        "missing_dates": 2,
        "deleted": 5,
        "total_fetched": 187,
        "current_nct_ids_count": 187
      }
    }
    ```

İsterseniz ek `GET` endpoint’leri yazarak denemeleri `nct_id`, condition, phase vb. alanlara göre sorgulayabilirsiniz.

---

### Loglama

Log konfigürasyonu `src/__init__.py` içinde:

- Logger adı: `clinicaltrials_etl`
- Log dosyası: `system_docs/logs/logs_YYYYMMDD.log`
- Tipik log mesajları:
  - CT API sağlık kontrolleri (`/version`, `/studies`)
  - Güncelleme özeti:
    - `[INSERT] NCTxxxxxx inserted ...`
    - `[UPDATE] NCTxxxxxx updated ...`
    - `[SKIP] NCTxxxxxx not updated ...`
    - `[DELETE] Removed X recruiting trials not present in latest API response`

Bu sayede Parser süreçlerini takip etmek ve hata ayıklamak oldukça kolaydır.

---

### Proje Dizini

Örnek proje yapısı (özet):

```text
.
├─ src/
│  ├─ __init__.py
│  ├─ worker/
│  │  └─ worker_main.py
│  └─ controller/
│     └─ controller_clinicaltrials.py
│
├─ system_docs/
│  ├─ config/
│  │  └─ ctg-oas-v2.yaml
│  ├─ data/
│  └─ logs/
│     └─ logs_YYYYMMDD.log
│
├─ helper_docs/
│  ├─ HELP.md
│  ├─ README.md (this file)
│  └─ requirements.xt
```
