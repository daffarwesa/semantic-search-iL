# Semantic Search & Vector Database

## Project Information

**Nama Project:**
Tech Knowledge Semantic Search API

**Tema Dataset:**
Teknologi & Pengembangan Perangkat Lunak (Web Development, Database, & DevOps Security)

**Deskripsi Singkat:**
Aplikasi REST API berbasis FastAPI yang mengimplementasikan pencarian semantik (*semantic search*) menggunakan model embedding multibahasa dari SentenceTransformers dan Qdrant sebagai *vector database*. Aplikasi ini mampu mencari dokumen teknologi berdasarkan kemiripan makna (*semantic similarity*) meskipun kata kunci pada kueri pengguna tidak sama persis dengan teks pada dataset.

---

# Dataset

### Jumlah Data
30 data

### Kategori yang Digunakan
4 kategori:
1. `backend` (8 data)
2. `frontend` (7 data)
3. `database` (8 data)
4. `devops_security` (7 data)

### Kenapa kalian memilih dataset tersebut?
Dataset bertema konsep teknologi dan pengembangan perangkat lunak dipilih karena istilah teknis sering memiliki banyak sinonim, parafrase, atau deskripsi fungsional yang berbeda-beda (misalnya istilah *"container"* sering dicari dengan kalimat *"membungkus aplikasi agar berjalan sama di semua komputer"*). Hal ini sangat ideal untuk menguji kemampuan *semantic search* dalam memahami konteks dan maksud pengguna dibandingkan pencocokan kata kunci biasa (*keyword search*).

---

# Tech Stack

* **Bahasa Pemrograman:** Python 3
* **Web Framework:** FastAPI & Uvicorn
* **Embedding Model:** SentenceTransformers (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`)
* **Vector Database:** Qdrant (`qdrant-client` mode *local persistent storage*)
* **Validasi Data:** Pydantic

---

# Menjalankan Aplikasi

Gunakan Python 3 dan jalankan perintah berikut dari direktori proyek. Saat pertama kali dijalankan, model embedding akan diunduh dari Hugging Face sehingga memerlukan koneksi internet.

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m uvicorn main:app --reload
```

Buka `http://127.0.0.1:8000/docs` untuk mencoba endpoint. Jalankan `POST /index` sebelum `POST /search`; indexing ulang akan membuat ulang collection dan mengganti data sebelumnya. Penyimpanan Qdrant berada di `qdrant_data/` dan hanya dapat diakses oleh satu proses aplikasi pada satu waktu dalam mode lokal.

---

# Application Flow

```text
Dataset
  |
  v
Embedding
  |
  v
Vector
  |
  v
Qdrant
```

Kemudian:

```text
User Query
  |
  v
Embedding
  |
  v
Qdrant Search
  |
  v
Top-K Results
```

**Penjelasan:**
1. **Proses Indexing (`POST /index`):** Aplikasi membaca seluruh data teks dan kategori dari file `data.json`. Setiap kalimat teks kemudian diproses oleh model `SentenceTransformer` untuk diubah menjadi representasi numerik berupa vektor berdimensi 384 (*embedding*). Vektor tersebut beserta metadata (`text` dan `category`) yang disimpan sebagai *payload* lalu dimasukkan ke dalam *collection* `tech_knowledge` pada Qdrant.
2. **Proses Pencarian (`POST /search`):** Ketika pengguna mengirimkan kueri pencarian beserta parameter `top_k`, kalimat kueri tersebut diubah terlebih dahulu menjadi vektor menggunakan model embedding yang sama. Qdrant kemudian menghitung kemiripan sudut antarvektor menggunakan metrik *Cosine Similarity* antara vektor kueri dan seluruh vektor yang tersimpan, lalu mengembalikan sejumlah `top_k` data dengan skor kemiripan tertinggi.

---

# Embedding Model

Model yang digunakan:
```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

### Menurut kalian, apa fungsi embedding model pada project ini?
Fungsi utama *embedding model* pada proyek ini adalah sebagai penerjemah makna teks ke dalam bentuk vektor numerik (384 dimensi) sehingga komputer dapat mengukur kedekatan semantik secara matematis. Karena model ini mendukung multibahasa (*multilingual*) dan dilatih untuk mengenali parafrase, kalimat kueri berbahasa Indonesia yang santai maupun istilah teknis berbahasa Inggris tetap dapat dipetakan ke ruang vektor yang berdekatan apabila memiliki makna yang serupa.

---

# Vector Database

### Apa fungsi Qdrant pada aplikasi kalian?
Qdrant berfungsi sebagai *vector database* yang menyimpan seluruh vektor hasil *embedding* dataset secara persisten di penyimpanan lokal (`qdrant_data/`), mengelola *collection* serta *payload* metadata, dan melakukan pencarian vektor terdekat (*nearest neighbor search*) menggunakan metrik *Cosine Similarity* secara cepat ketika ada permintaan dari endpoint `/search`.

### Apa saja data yang kalian simpan di payload?
Data yang disimpan di dalam *payload* setiap *point* pada Qdrant adalah:
* `text`: Teks asli penjelasan konsep teknologi dari dataset.
* `category`: Label kategori dari dokumen tersebut (`backend`, `frontend`, `database`, atau `devops_security`).

---

# API Endpoint

* **`GET /health`** — Mengecek status kesehatan server API, nama model embedding yang dimuat, dimensi vektor, dan nama *collection* Qdrant.
* **`POST /index`** — Membaca dataset dari `data.json`, membuat ulang *collection* Qdrant, menghasilkan vektor embedding, dan menyimpan seluruh data ke Qdrant.
* **`POST /search`** — Menerima input `query` (teks pencarian) dan `top_k` (jumlah hasil maksimal), lalu mengembalikan daftar dokumen paling relevan beserta kategori dan *similarity score*-nya.

---

# Example Request

```json
{
  "query": "framework python untuk membuat server API",
  "top_k": 3
}
```

---

# Example Response

```json
{
  "query": "framework python untuk membuat server API",
  "top_k": 3,
  "results": [
    {
      "text": "Django menyediakan fitur lengkap bawaan seperti ORM dan panel admin untuk membuat aplikasi web Python.",
      "category": "backend",
      "score": 0.5628
    },
    {
      "text": "Node.js memungkinkan eksekusi kode JavaScript di sisi server untuk membangun aplikasi jaringan yang skalabel.",
      "category": "backend",
      "score": 0.4821
    },
    {
      "text": "GraphQL adalah bahasa kueri untuk API yang memungkinkan klien meminta data secara spesifik sesuai kebutuhan.",
      "category": "backend",
      "score": 0.4785
    }
  ]
}
```

---

# Experiment 1 - Semantic Search

## Query 1

**Query:**
`alat untuk membungkus aplikasi supaya jalan sama di semua komputer`

**Top Result:**
`"Docker mengemas aplikasi beserta seluruh dependensinya ke dalam container agar dapat berjalan konsisten di berbagai lingkungan."` (Category: `devops_security`)

**Similarity Score:**
`0.5824`

**Menurut kalian apakah hasilnya relevan? Kenapa?**
Sangat relevan. Meskipun kueri tidak menyebut kata "Docker" maupun "container" dan menggunakan bahasa sehari-hari ("membungkus aplikasi", "jalan sama di semua komputer"), model embedding mampu menangkap kesamaan makna dengan kalimat "mengemas aplikasi... agar dapat berjalan konsisten di berbagai lingkungan" pada deskripsi Docker.

---

## Query 2

**Query:**
`cara mengamankan kata sandi pengguna sebelum masuk ke tabel`

**Top Result:**
`"Password hashing menggunakan algoritma seperti bcrypt mengubah kata sandi menjadi string acak satu arah sebelum disimpan ke database."` (Category: `devops_security`)

**Similarity Score:**
`0.436`

**Menurut kalian apakah hasilnya relevan? Kenapa?**
Relevan. Sistem berhasil mengaitkan maksud "mengamankan kata sandi sebelum masuk ke tabel" dengan konsep *password hashing* sebelum disimpan ke database, meskipun istilah teknis seperti "hashing" atau "bcrypt" tidak ditulis dalam kueri.

---

## Query 3

**Query:**
`penyimpanan sementara di memori RAM agar akses data lebih ngebut`

**Top Result:**
`"Redis berfungsi sebagai penyimpanan data in-memory berkecepatan tinggi yang sering dimanfaatkan untuk caching dan manajemen sesi."` (Category: `database`)

**Similarity Score:**
`0.7571`

**Menurut kalian apakah hasilnya relevan? Kenapa?**
Sangat relevan dengan skor kemiripan tinggi (`0.7571`). Model memahami bahwa "penyimpanan sementara di memori RAM" bermakna sama dengan "penyimpanan data in-memory" dan "caching", serta "lebih ngebut" selaras dengan "berkecepatan tinggi".

---

## Query 4

**Query:**
`mendesain tampilan website agar rapi di layar HP maupun laptop`

**Top Result:**
`"Responsive web design memastikan tampilan halaman dapat menyesuaikan ukuran layar perangkat mobile, tablet, maupun desktop."` (Category: `frontend`)

**Similarity Score:**
`0.7403`

**Menurut kalian apakah hasilnya relevan? Kenapa?**
Sangat relevan (`0.7403`). Model berhasil memetakan kata "HP" ke "mobile" dan "laptop" ke "desktop", serta menghubungkan tujuan "tampilan rapi di berbagai layar" dengan definisi *Responsive web design*.

---

## Query 5

**Query:**
`tempat menyimpan angka vektor untuk pencarian berbasis makna`

**Top Result:**
`"Qdrant adalah vector database open-source yang dirancang untuk menyimpan dan mencari embedding berdimensi tinggi secara cepat."` (Category: `database`)

**Similarity Score:**
`0.4688`

**Menurut kalian apakah hasilnya relevan? Kenapa?**
Relevan. Meskipun kueri mendeskripsikan konsepnya secara umum ("tempat menyimpan angka vektor"), sistem tepat mengarahkannya ke Qdrant yang berfungsi menyimpan dan mencari *embedding* berdimensi tinggi.

---

# Experiment 2 - Top-K

Gunakan query yang sama.

### Query
`teknologi untuk membangun tampilan antarmuka web modern`

---

## Top-K = 1

Actual Result:
```json
{
  "query": "teknologi untuk membangun tampilan antarmuka web modern",
  "top_k": 1,
  "results": [
    {
      "text": "Responsive web design memastikan tampilan halaman dapat menyesuaikan ukuran layar perangkat mobile, tablet, maupun desktop.",
      "category": "frontend",
      "score": 0.676
    }
  ]
}
```

---

## Top-K = 3

Actual Result:
```json
{
  "query": "teknologi untuk membangun tampilan antarmuka web modern",
  "top_k": 3,
  "results": [
    {
      "text": "Responsive web design memastikan tampilan halaman dapat menyesuaikan ukuran layar perangkat mobile, tablet, maupun desktop.",
      "category": "frontend",
      "score": 0.676
    },
    {
      "text": "Figma digunakan oleh desainer UI/UX untuk membuat wireframe, prototipe interaktif, dan sistem desain antarmuka.",
      "category": "frontend",
      "score": 0.4937
    },
    {
      "text": "Tailwind CSS adalah framework CSS utility-first yang mempercepat pembuatan desain responsif langsung di dalam markup HTML.",
      "category": "frontend",
      "score": 0.493
    }
  ]
}
```

---

## Top-K = 5

Actual Result:
```json
{
  "query": "teknologi untuk membangun tampilan antarmuka web modern",
  "top_k": 5,
  "results": [
    {
      "text": "Responsive web design memastikan tampilan halaman dapat menyesuaikan ukuran layar perangkat mobile, tablet, maupun desktop.",
      "category": "frontend",
      "score": 0.676
    },
    {
      "text": "Figma digunakan oleh desainer UI/UX untuk membuat wireframe, prototipe interaktif, dan sistem desain antarmuka.",
      "category": "frontend",
      "score": 0.4937
    },
    {
      "text": "Tailwind CSS adalah framework CSS utility-first yang mempercepat pembuatan desain responsif langsung di dalam markup HTML.",
      "category": "frontend",
      "score": 0.493
    },
    {
      "text": "Node.js memungkinkan eksekusi kode JavaScript di sisi server untuk membangun aplikasi jaringan yang skalabel.",
      "category": "backend",
      "score": 0.4571
    },
    {
      "text": "Next.js memperluas kemampuan React dengan fitur server-side rendering dan pembuatan situs statis untuk performa SEO.",
      "category": "frontend",
      "score": 0.4544
    }
  ]
}
```

---

### Apa perubahan yang kalian lihat ketika nilai Top-K diperbesar?
Ketika nilai `top_k` diperbesar dari 1 menjadi 3 dan 5, jumlah dokumen yang dikembalikan bertambah sesuai nilai `top_k` dengan urutan peringkat dan skor kemiripan yang menurun secara berurutan (dari `0.676` turun hingga `0.4544`). Hasil teratas tetap sama, sementara posisi bawah mulai diisi oleh dokumen yang memiliki kemiripan makna lebih rendah, bahkan pada `top_k = 5` muncul dokumen dari kategori `backend` (Node.js) karena sama-sama menyinggung pembangunan aplikasi web modern.

### Apakah menambah Top-K selalu membuat hasil pencarian menjadi lebih baik?
Tidak selalu. Berdasarkan hasil eksperimen, memperbesar `top_k` memang meningkatkan cakupan (*recall*) sehingga pengguna mendapat lebih banyak alternatif jawaban yang masih relevan (seperti munculnya Figma dan Tailwind CSS pada `top_k = 3`). Namun, jika `top_k` terlalu besar dibandingkan jumlah data relevan yang tersedia di database, sistem akan mulai menyertakan *noise* atau dokumen yang kurang sesuai dengan maksud utama kueri (seperti masuknya Node.js dari kategori `backend` pada peringkat ke-4 saat kueri sebenarnya menanyakan tampilan antarmuka `frontend`).

---

# Experiment 3 - Bad Retrieval

### Query
`resep masakan nasi goreng pedas`

### Actual Results
```json
{
  "query": "resep masakan nasi goreng pedas",
  "top_k": 3,
  "results": [
    {
      "text": "Redis berfungsi sebagai penyimpanan data in-memory berkecepatan tinggi yang sering dimanfaatkan untuk caching dan manajemen sesi.",
      "category": "database",
      "score": 0.1468
    },
    {
      "text": "Docker mengemas aplikasi beserta seluruh dependensinya ke dalam container agar dapat berjalan konsisten di berbagai lingkungan.",
      "category": "devops_security",
      "score": 0.1353
    },
    {
      "text": "FastAPI adalah framework web modern berbasis Python yang sangat cepat untuk membangun REST API.",
      "category": "backend",
      "score": 0.099
    }
  ]
}
```

### Similarity Score
* Peringkat 1 (Redis): `0.1468`
* Peringkat 2 (Docker): `0.1353`
* Peringkat 3 (FastAPI): `0.099`

### Kenapa menurut kalian hasil tersebut kurang relevan?
Hasil tersebut sama sekali tidak relevan karena kueri menanyakan topik kuliner ("resep masakan nasi goreng pedas"), sedangkan seluruh hasil yang dikembalikan adalah istilah teknis pengembangan perangkat lunak (Redis, Docker, dan FastAPI).

### Menurut kalian apa yang mungkin menyebabkan hasil tersebut?
Ada dua penyebab utama:
1. **Keterbatasan cakupan dataset (*out-of-domain query*):** Seluruh 30 dokumen di dalam Qdrant hanya berisi topik teknologi, sehingga tidak ada satu pun vektor yang merepresentasikan topik makanan.
2. **Sifat algoritma *Nearest Neighbor* tanpa *Score Threshold*:** Vector database Qdrant selalu mencari `top_k` vektor dengan jarak sudut terdekat yang tersedia di dalam koleksi. Karena aplikasi belum menerapkan batas ambang skor minimal (*score threshold*, misalnya hanya menerima skor `>= 0.35`), Qdrant tetap memaksa mengembalikan 3 dokumen teratas meskipun skor *cosine similarity*-nya sangat rendah (`0.099`–`0.1468`) dan secara makna tidak berhubungan.

---

# Personal Reflection

### 1. Sebelum mengerjakan tugas ini, bagaimana kalian membayangkan sebuah search engine bekerja? Apakah ada perbedaan setelah mempelajari semantic search?
Sebelumnya saya membayangkan mesin pencari bekerja dengan cara mencocokkan potongan kata atau karakter yang sama persis (*exact match* seperti query SQL `LIKE '%kata%'`) atau menghitung frekuensi kemunculan kata kunci tertentu di dalam dokumen. Setelah mempelajari dan mempraktikkan *semantic search*, saya memahami bahwa pencarian modern dapat memahami maksud dan konteks di balik kalimat menggunakan representasi vektor, sehingga dua kalimat dengan pilihan kata yang berbeda total tetap bisa ditemukan selama maknanya berdekatan.

### 2. Menurut kalian apa perbedaan terbesar antara keyword search dan semantic search?
Perbedaan terbesarnya terletak pada dasar pencocokannya: *keyword search* mencocokkan bentuk literal kata (leksikal), sehingga rentan gagal jika pengguna memakai sinonim, bahasa gaul, atau susunan kalimat yang berbeda. Sebaliknya, *semantic search* membandingkan makna konseptual (semantik) melalui jarak antarvektor di ruang multidimensi, sehingga tetap akurat meskipun tidak ada satu pun kata yang sama persis antara kueri dan dokumen.

### 3. Menurut kalian apa fungsi embedding di dalam semantic search?
*Embedding* berfungsi untuk mengonversi data tidak terstruktur seperti teks kalimat menjadi deretan angka (vektor) yang menyimpan informasi makna dan konteksnya. Tanpa *embedding*, komputer tidak dapat menghitung seberapa "mirip" arti dua kalimat yang berbeda kata menggunakan rumus matematika seperti *cosine similarity*.

### 4. Kenapa embedding tidak cukup hanya disimpan di list Python jika jumlah data menjadi sangat banyak?
Menyimpan vektor di *list* Python biasa berarti seluruh data harus dimuat ke dalam memori RAM dan pencariannya harus dilakukan satu per satu secara linear (*brute-force scan*) setiap kali ada kueri masuk. Jika data mencapai jutaan vektor, proses tersebut akan sangat lambat, memakan RAM besar, serta tidak memiliki fitur manajemen data persisten, indeks pencarian cepat (seperti HNSW), maupun penyaringan metadata seperti yang disediakan *vector database* khusus seperti Qdrant.

### 5. Bagian project mana yang paling sulit kalian pahami?
Bagian yang awalnya paling menantang untuk dipahami adalah bagaimana sebuah kalimat teks bisa direpresentasikan menjadi ratusan angka desimal (*vector embedding* 384 dimensi) serta bagaimana perhitungan sudut (*cosine similarity*) di ruang multidimensi tersebut dapat mencerminkan kedekatan makna bahasa manusia secara akurat.

### 6. Bagian kode mana yang paling banyak dibantu oleh AI?
Bagian kode yang paling banyak dibantu oleh AI adalah penyusunan struktur endpoint FastAPI pada `main.py`—khususnya cara mengintegrasikan `SentenceTransformer` dengan metode `qdrant.create_collection`, `PointStruct`, `qdrant.upsert`, serta sintaks terbaru `qdrant.query_points`—dan pembuatan 30 variasi dataset awal di `data.json`.

### 7. Jelaskan dengan bahasa kalian sendiri bagaimana bagian kode tersebut bekerja.
Pada endpoint `/index`, kode membaca daftar objek JSON dari `data.json`, lalu mengekstrak seluruh nilai `"text"` ke dalam satu list untuk diubah secara massal menjadi vektor menggunakan `model.encode(texts)`. Setiap hasil vektor kemudian dipasangkan dengan nomor `id` unik dan metadata `payload` (`text` dan `category`) menggunakan `PointStruct`, lalu disimpan ke Qdrant lewat `qdrant.upsert()`. Saat endpoint `/search` dipanggil, teks `request.query` diubah menjadi vektor tunggal, lalu `qdrant.query_points()` membandingkan vektor kueri tersebut dengan semua vektor di database dan mengurutkan hasilnya dari skor kemiripan tertinggi hingga sejumlah `top_k`.

### 8. Menurut kalian, aplikasi semantic search yang kalian buat bisa dikembangkan menjadi aplikasi apa jika project ini dilanjutkan?
Aplikasi ini sangat potensial dikembangkan menjadi sistem **Retrieval-Augmented Generation (RAG) untuk dokumentasi teknis internal atau asisten belajar pemrograman**. Dengan menambahkan antarmuka web dan menghubungkan hasil *retrieval* Qdrant ke sebuah Large Language Model (LLM), aplikasi dapat menjawab pertanyaan developer secara natural berdasarkan basis pengetahuan dokumentasi yang terverifikasi tanpa halusinasi.

---

# AI Usage

### AI tools yang digunakan
Gemini (penyusunan panduan dan template) dan OpenCode (implementasi proyek serta pengujian melalui API).

### AI digunakan untuk membantu bagian apa?
AI digunakan untuk membantu merancang tahapan pengerjaan proyek, menyusun 30 contoh data bervariasi pada `data.json`, menyusun kerangka kode API pada `main.py` (integrasi FastAPI, SentenceTransformers, dan Qdrant), serta merapikan struktur dokumentasi `README.md`.

### Bagian apa yang kalian ubah atau tentukan sendiri setelah mendapatkan hasil dari AI?
Lingkungan pengembangan lokal menggunakan *virtual environment* dan dependensi pada `requirements.txt`. Struktur file dan `.gitignore` diatur agar folder `qdrant_data/` tidak ikut terunggah. Hasil eksperimen diperoleh dari request HTTP langsung ke server API yang berjalan lokal, bukan melalui Swagger UI (`/docs`). Skor yang tercantum berasal dari respons aktual endpoint `/search`.
