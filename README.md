# Dify + PaddleOCR + Ollama Doc Extractor

Local multi-file document & invoice extraction pipeline using PaddleOCR (FastAPI + Docker), Dify Workflow, and Ollama (Qwen 2.5).

## Files Included
- Dockerfile & docker-compose.yml: PaddleOCR CPU API container running on port 8866
- server.py: FastAPI endpoint (/ocr) for PDF and image text extraction
- dify-doc-extractor.ifpkg: Exported Dify multi-file workflow package
