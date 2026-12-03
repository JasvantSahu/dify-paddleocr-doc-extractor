from fastapi import FastAPI, UploadFile, File
from paddleocr import PaddleOCR
import pypdfium2 as pdfium
import numpy as np, shutil, os, uuid

app = FastAPI()
ocr = PaddleOCR(enable_mkldnn=False, use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False, text_det_limit_side_len=960)

@app.post('/ocr')
def extract_text(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower() or '.pdf'
    temp_path = f'/tmp/{uuid.uuid4()}{ext}'
    with open(temp_path, 'wb') as buffer:
        shutil.copyfileobj(file.file, buffer)
    try:
        pages = []
        if ext == '.pdf':
            pdf = pdfium.PdfDocument(temp_path)
            for i in range(len(pdf)):
                img = np.array(pdf[i].render(scale=110/72).to_pil().convert('RGB'))
                res = ocr.predict(img)
                pages.append('\n'.join(res[0]['rec_texts']) if res else '')
            pdf.close()
        else:
            res = ocr.predict(temp_path)
            pages = ['\n'.join(r['rec_texts']) for r in res]
        full_text = '\n\n--- PAGE BREAK ---\n\n'.join(pages)
        return {'text': full_text, 'page_count': len(pages)}
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
