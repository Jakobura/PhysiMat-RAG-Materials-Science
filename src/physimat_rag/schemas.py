from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

@dataclass
class DocumentRecord:
    text: str
    source: str
    document_type: str
    page: Optional[int] = None
    section: Optional[str] = None
    sheet: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    def to_metadata(self) -> Dict[str, Any]:
        data = asdict(self)
        data.pop("text", None)
        meta = data.pop("metadata", None) or {}
        clean = {k: v for k, v in data.items() if v is not None}
        clean.update({str(k): str(v) for k, v in meta.items() if v is not None})
        return clean
