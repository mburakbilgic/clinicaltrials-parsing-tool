# Clinical Trials ETL – Help Guide / Yardım Kılavuzu

---

## English

### 1. Prerequisites

- **Python**: 3.10+ installed and available in `PATH`
- **MongoDB**: Community Edition running on `localhost:27017`
- **Git** (optional but recommended)

> The project expects a MongoDB database named `clinical_trials` and a collection named `clinical_trials` (see `src/__init__.py`).

---

### 2. MongoDB Installation

#### 2.1. Windows (MongoDB Community Edition)

1. Go to the official MongoDB download page and download:
   - **MongoDB Community Server** for Windows (`.msi` installer).
2. Run the installer:
   - Choose **Complete** installation.
   - Select **Run service as Network Service user** (default is ok).
   - Service name can remain as `MongoDB`.
3. Finish the installation.
4. Verify the service:
   - Press `Win + R`, type `services.msc`, check that **MongoDB** service is **Running**.
5. (Optional) Install **MongoDB Shell (mongosh)** from MongoDB website to interact with the database.

After installation, MongoDB should listen on `mongodb://localhost:27017`.

---

#### 2.2. Linux (Ubuntu / Debian-based)

On Ubuntu/Debian-based systems:

1. Update package list:

   ```bash
   sudo apt update
   ```

2. Install MongoDB Community (example for Ubuntu where MongoDB is available in repositories):

   ```bash
   sudo apt install -y mongodb
   ```

   Or, if you use the official MongoDB repository, follow MongoDB’s Debian/Ubuntu installation guide, then run:

   ```bash
   sudo systemctl enable mongod
   sudo systemctl start mongod
   ```

3. Check service status:

   ```bash
   sudo systemctl status mongod
   ```

   You should see `active (running)`.

MongoDB will usually be available at `mongodb://localhost:27017`.

> For other distributions (CentOS, Rocky, Arch, etc.), follow the official MongoDB documentation for your distro, but the end result should still be a running `mongod` on port `27017`.

---

### 3. Creating the Database and Collection

You can create the database and collection from the Mongo shell (`mongosh`) or from the application code.  
To create them manually:

1. Open the shell:

   ```bash
   mongosh
   ```

2. In the shell:

   ```javascript
   use clinical_trials

   db.createCollection("clinical_trials")
   ```

If you don’t create them manually, MongoDB will create the database and collection automatically when the application first writes data to them.

---

### 4. Python Virtual Environment Setup

It is recommended to run the project inside a **virtual environment** so that dependencies do not conflict with your global Python installation.

#### 4.1. Create virtual environment

From the project root (where `requirements.txt` lives):

```bash
python -m venv venv
```

This will create a folder named `venv/` in the project directory.

#### 4.2. Activate virtual environment

- **Windows – Command Prompt**

  ```bat
  venv\Scripts\Activate
  ```

- **Windows – PowerShell**

  ```powershell
  venv\Scripts\Activate.ps1
  ```

- **Linux / macOS – bash/zsh**

  ```bash
  source venv/bin/activate
  ```

After activation, your terminal prompt should show something like `(venv)` at the beginning.

To **deactivate**:

```bash
deactivate
```

---

### 5. Installing Python Dependencies

Once the virtual environment is active and you are in the project root directory:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install all libraries needed by the project (FastAPI, PyMongo, requests, yaml, etc.).

---

### 6. (Optional) Running the Application

If your entry point is, for example, `main.py` with a FastAPI app:

```bash
uvicorn main:app --reload
```

Or if you have a specific module (update as needed):

```bash
uvicorn src.controller.controller_main:app --reload
```

Then open your browser at:

- `http://127.0.0.1:8000`
- or API docs at `http://127.0.0.1:8000/docs`

---

## Türkçe

### 1. Ön Koşullar

- **Python**: 3.10+ kurulu ve `PATH` içinde olmalı
- **MongoDB**: Community Edition, `localhost:27017` üzerinde çalışan bir servis
- **Git** (zorunlu değil ama tavsiye edilir)

> Proje, `clinical_trials` isimli bir MongoDB veritabanı ve içinde `clinical_trials` isimli bir collection bekliyor (`src/__init__.py` içinde bu şekilde tanımlı).

---

### 2. MongoDB Kurulumu

#### 2.1. Windows (MongoDB Community Edition)

1. Resmi MongoDB indirme sayfasına gidip:
   - **MongoDB Community Server** Windows (`.msi`) kurulum dosyasını indir.
2. Kurulum dosyasını çalıştır:
   - **Complete** kurulumu seç.
   - **Run service as Network Service user** seçeneğini değiştirmeden bırakabilirsin.
   - Servis adı genelde `MongoDB` olarak kalabilir.
3. Kurulumu bitir.
4. Servisin çalıştığını kontrol et:
   - `Win + R` → `services.msc` yaz → listeden **MongoDB** servisine bak → **Running** olduğundan emin ol.
5. (Opsiyonel) MongoDB ile komut satırından konuşmak için **MongoDB Shell (mongosh)** da kurabilirsin.

Kurulumdan sonra MongoDB, varsayılan olarak `mongodb://localhost:27017` adresinde dinleyecektir.

---

#### 2.2. Linux (Ubuntu / Debian tabanlı)

Ubuntu/Debian için örnek kurulum:

1. Paket listesini güncelle:

   ```bash
   sudo apt update
   ```

2. MongoDB Community paketini kur:

   ```bash
   sudo apt install -y mongodb
   ```

   veya resmi MongoDB deposunu ekledikten sonra:

   ```bash
   sudo systemctl enable mongod
   sudo systemctl start mongod
   ```

3. Servis durumunu kontrol et:

   ```bash
   sudo systemctl status mongod
   ```

   Çıktıda `active (running)` görmelisin.

MongoDB yine `mongodb://localhost:27017` üzerinden ulaşılabilir olacaktır.

> Diğer dağıtımlar (CentOS, Rocky, Arch vs.) için kendi dağıtımına özel resmi MongoDB dokümantasyonunu takip et; sonuçta yine çalışan bir `mongod` servisi ve 27017 portu olmalı.

---

### 3. Veritabanı ve Collection Oluşturma

Veritabanı ve collection’ı **mongosh** üzerinden elle oluşturabilir veya uygulamanın kendisine bırakabilirsin.  
Elle oluşturmak için:

1. Shell’i aç:

   ```bash
   mongosh
   ```

2. Shell içinde:

   ```javascript
   use clinical_trials

   db.createCollection("clinical_trials")
   ```

Eğer bunları yapmazsan da, uygulama ilk kayıt yazdığında MongoDB ilgili veritabanını ve collection’ı otomatik oluşturur.

---

### 4. Python Sanal Ortam (virtualenv) Kurulumu

Projeyi **sanal ortam (virtual environment)** içinde çalıştırmak, sisteme kurulu diğer Python paketleriyle çakışmayı engeller.

#### 4.1. Sanal ortam oluşturma

Proje kök dizininde (`requirements.txt` dosyasının olduğu yerde):

```bash
python -m venv venv
```

Bu komut, proje içinde `venv/` isimli bir klasör oluşturur.

#### 4.2. Sanal ortamı aktifleştirme

- **Windows – Command Prompt**

  ```bat
  venv\Scripts\Activate
  ```

- **Windows – PowerShell**

  ```powershell
  venv\Scripts\Activate.ps1
  ```

- **Linux / macOS – bash/zsh**

  ```bash
  source venv/bin/activate
  ```

Aktif olduğunda terminal başında `(venv)` ifadesini görmelisin.

Sanal ortamdan çıkmak için:

```bash
deactivate
```

---

### 5. Python Bağımlılıklarının Kurulumu

Sanal ortam **aktif** iken ve proje kök dizinindeyken:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Bu komutlar, projede kullanılan tüm kütüphaneleri (FastAPI, PyMongo, requests, yaml vb.) kurar.

---

### 6. (Opsiyonel) Uygulamayı Çalıştırma

Eğer giriş noktası `main.py` gibi bir dosyadaysa ve içinde `app` isimli bir FastAPI instance’ı varsa:

```bash
uvicorn main:app --reload
```

Ya da projedeki gerçek modüle göre (örnek):

```bash
uvicorn src.controller.controller_main:app --reload
```

Daha sonra tarayıcıdan:

- `http://127.0.0.1:8000`
- veya API dokümantasyonu için `http://127.0.0.1:8000/docs`

adreslerine gidebilirsin.

---