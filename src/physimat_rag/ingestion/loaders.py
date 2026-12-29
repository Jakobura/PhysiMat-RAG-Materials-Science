from pathlib import Path
from typing import List
import io
import fitz
import pandas as pd

from physimat_rag.schemas import DocumentRecord


def _decode_text(data: bytes) -> str:
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def load_pdf(name: str, data: bytes) -> List[DocumentRecord]:
    records = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                records.append(
                    DocumentRecord(
                        text=text,
                        source=name,
                        document_type="pdf",
                        page=page_num,
                    )
                )
    return records


def load_txt(name: str, data: bytes) -> List[DocumentRecord]:
    return [
        DocumentRecord(
            text=_decode_text(data),
            source=name,
            document_type="txt",
        )
    ]


def dataframe_to_records(df: pd.DataFrame, source: str, document_type: str, sheet=None):
    records = []
    df = df.copy()
    df.columns = [str(c) for c in df.columns]
    for idx, row in df.iterrows():
        fields = []
        for col in df.columns:
            val = row[col]
            if pd.notna(val):
                fields.append(f"{col}: {val}")
        if fields:
            records.append(
                DocumentRecord(
                    text=" | ".join(fields),
                    source=source,
                    document_type=document_type,
                    sheet=sheet,
                    metadata={"row": int(idx) + 2},
                )
            )
    return records


def load_csv(name: str, data: bytes) -> List[DocumentRecord]:
    df = pd.read_csv(io.BytesIO(data))
    return dataframe_to_records(df, name, "csv")


def load_excel(name: str, data: bytes) -> List[DocumentRecord]:
    excel = pd.ExcelFile(io.BytesIO(data))
    records = []
    for sheet in excel.sheet_names:
        df = pd.read_excel(excel, sheet_name=sheet)
        records.extend(dataframe_to_records(df, name, "excel", sheet=sheet))
    return records


def load_document(name: str, data: bytes) -> List[DocumentRecord]:
    suffix = Path(name).suffix.lower()
    if suffix == ".pdf":
        return load_pdf(name, data)
    if suffix == ".txt":
        return load_txt(name, data)
    if suffix == ".csv":
        return load_csv(name, data)
    if suffix in {".xlsx", ".xls"}:
        return load_excel(name, data)
    raise ValueError(f"Unsupported file type: {suffix}")
