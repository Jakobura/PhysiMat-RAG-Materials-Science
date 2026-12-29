from typing import List
from physimat_rag.schemas import DocumentRecord


def chunk_text(text: str, chunk_size: int, overlap: int):
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)

        if end < n:
            split_candidates = [
                text.rfind("\n\n", start, end),
                text.rfind(". ", start, end),
                text.rfind("\n", start, end),
            ]
            split = max(split_candidates)
            if split > start + chunk_size // 2:
                end = split + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= n:
            break
        start = max(0, end - overlap)

    return chunks


def chunk_records(records: List[DocumentRecord], chunk_size: int, overlap: int):
    output = []
    for record in records:
        # Tabular rows are already semantically compact and should remain intact.
        if record.document_type in {"csv", "excel"}:
            output.append(record)
            continue

        pieces = chunk_text(record.text, chunk_size, overlap)
        for i, piece in enumerate(pieces):
            metadata = dict(record.metadata or {})
            metadata["chunk_index"] = i
            output.append(
                DocumentRecord(
                    text=piece,
                    source=record.source,
                    document_type=record.document_type,
                    page=record.page,
                    section=record.section,
                    sheet=record.sheet,
                    metadata=metadata,
                )
            )
    return output
