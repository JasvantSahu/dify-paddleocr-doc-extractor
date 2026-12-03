# Dify + PaddleOCR + Ollama Doc Extractor

Local multi-file document & invoice extraction pipeline using **PaddleOCR** (FastAPI + Docker), **Dify Workflow**, and **Ollama (qwen2.5:3b)**.

## Repository Files
- Dockerfile & docker-compose.yml: PaddleOCR CPU API container running on port 8866
- server.py: FastAPI endpoint (/ocr) for PDF and image text extraction
- dify-doc-extractor.ifpkg: Exported Dify multi-file workflow package

---

## Setup Guide for New Systems

### Prerequisites
Install these three tools on your machine first:
1. **Docker Desktop** (installed and running)
2. **Git**
3. **Ollama** - install and pull the Qwen 2.5 model:
   ```powershell
   ollama pull qwen2.5:3b
   ```

---

### Step 1: Clone This Repository & Start PaddleOCR
1. Open PowerShell and run:
   ```powershell
   git clone https://github.com/JasvantSahu/dify-paddleocr-doc-extractor.git
   cd dify-paddleocr-doc-extractor
   ```
2. Pull the base image and start the PaddleOCR API container:
   ```powershell
   docker pull paddlepaddle/paddle:3.3.0
   docker compose up -d --build
   ```
3. Wait for the models to download and verify the server is running:
   ```powershell
   docker logs -f paddleocr
   ```
   *(Press `Ctrl + C` once you see `Uvicorn running on http://0.0.0.0:8866`).*

---

### Step 2: Set Up Self-Hosted Dify
1. In a separate folder (e.g., `D:\dify`), clone Dify and create `.env`:
   ```powershell
   git clone https://github.com/langgenius/dify.git
   cd dify\docker
   copy .env.example .env
   ```
2. Allow Dify to access `host.docker.internal` and increase HTTP read timeout:
   ```powershell
   $envFile = "$PWD\.env"
   $content = Get-Content $envFile -Raw
   $content = $content -replace "(?m)^SSRF_PROXY_ALLOW_PRIVATE_IPS=.*", ""
   $content += "`nSSRF_PROXY_ALLOW_PRIVATE_IPS=172.16.0.0/12,192.168.0.0/16,10.0.0.0/8,127.0.0.1/32`nHTTP_REQUEST_MAX_READ_TIMEOUT=600`n"
   [System.IO.File]::WriteAllText($envFile, $content)
   ```
3. Increase `ssrf_proxy` timeout for multi-page PDFs:
   ```powershell
   $squidConf = "$PWD\ssrf_proxy\squid.conf.template"
   $conf = Get-Content $squidConf -Raw
   if ($conf -notmatch "read_timeout") {
       $conf += "`nread_timeout 10 minutes`n"
       [System.IO.File]::WriteAllText($squidConf, $conf)
   }
   ```
4. Start Dify:
   ```powershell
   docker compose up -d
   ```

---

### Step 3: Connect Ollama & Import the Workflow in Dify
1. Open `http://localhost` in your browser and create an admin account.
2. **Connect Ollama:**
   - Go to **Profile (top right) -> Settings -> Model Provider -> Ollama**
   - Install the Ollama plugin if prompted, then click **Add Model**:
     - **Model Type:** `LLM`
     - **Model Name:** `qwen2.5:3b`
     - **Base URL:** `http://host.docker.internal:11434`
3. **Import Workflow:**
   - Go to **Studio -> Import DSL / Import App**
   - Upload `dify-doc-extractor.ifpkg` from this repository.
4. **Verify & Publish:**
   - Open the imported workflow, verify `qwen2.5:3b` is selected inside the `LLM` node, run a **Test Run**, and click **Publish**.