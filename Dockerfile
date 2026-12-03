FROM paddlepaddle/paddle:3.3.0
WORKDIR /app
RUN pip install --no-cache-dir "paddleocr[all]" fastapi uvicorn python-multipart
