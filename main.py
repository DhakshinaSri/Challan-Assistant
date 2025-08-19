import re
import io
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from PIL import Image
import pytesseract
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mapping for challan types and their required fields
CHALLAN_FIELDS = {
    "Deposit": ["Account Number", "Account Holder Name", "Branch", "IFSC Code", "Amount"],
    "Withdrawal": ["Account Number", "Account Holder Name", "Branch", "IFSC Code", "Amount", "Cheque Number"],
    "Fee Payment": ["Account Number", "Account Holder Name", "Branch", "IFSC Code", "Amount", "Fee Type"]
}

@app.post("/upload-challan/")
async def upload_challan(
    challan_type: str = Form(...),
    file: UploadFile = File(...)
):
    # 1. Validate challan type
    if challan_type not in CHALLAN_FIELDS:
        return JSONResponse(
            content={"error": "Invalid challan type."},
            status_code=400
        )

    # 2. Validate file type
    if not file.content_type.startswith("image/"):
        return JSONResponse(
            content={"error": "Invalid file type. Upload an image."},
            status_code=400
        )

    # 3. OCR extraction
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image)

    # 4. Extract fields from OCR text
    customer_care_match = re.search(r"Customer Care No\s*:\s*([^\n]+)", text)
    name_match = re.search(r"Name\s*\n+([^\n]+)", text)
    ifsc_match = re.search(r"IFSC Code\s*:\s*([^\n]+)", text)

    customer_care = customer_care_match.group(1).strip() if customer_care_match else ""
    name_block = name_match.group(1).strip() if name_match else ""
    ifsc_code  = ifsc_match.group(1).strip()   if ifsc_match else ""

    account_number       = name_block.split()[0] if name_block else ""
    account_holder_name  = customer_care.split()[-1] if customer_care else ""

    # If any required OCR fields are missing -> return error
    if not account_number or not account_holder_name or not ifsc_code:
        return JSONResponse(
            content={
                "error": "Unable to extract all required fields. Please upload a clearer image."
            },
            status_code=400
        )

    # 5. Normalize IFSC
    prefix = ifsc_code[:4]   # UBIN
    suffix = ifsc_code[4:]
    suffix = suffix.replace("O", "0").replace("S", "5")
    cleaned_ifsc = prefix + suffix

    # 6. Prepare final form fields
    ocr_data = {
        "Account Number": account_number,
        "Account Holder Name": account_holder_name,
        "IFSC Code": cleaned_ifsc
    }

    result = {}
    for field in CHALLAN_FIELDS[challan_type]:
        result[field] = ocr_data.get(field, "")

    return JSONResponse(content=result)
