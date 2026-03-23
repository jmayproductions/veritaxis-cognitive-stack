from __future__ import annotations
from typing import Dict, Any, List
import re
TBD_PATTERNS=re.compile(r"\b(TBD|T\.B\.D\.|N/?A|BY OTHERS|SEE SPEC|VERIFY|TBC|\?)\b", re.IGNORECASE)
def coverage_report(pdf_path: str, expected: List[str] | None=None, ocr_report: List[Dict[str,Any]] | None=None) -> Dict[str,Any]:
    from table_extractor import extract_tables
    from schedule_parser import parse_schedules
    expected=expected or ['doors','windows','finishes']
    tables=extract_tables(pdf_path); schedules=parse_schedules(tables)
    found={k:len(v) for k,v in schedules.items()}
    missing=[k for k in expected if found.get(k,0)==0]
    tbd={}
    for kind,rows in schedules.items():
        cnt=0
        for r in rows:
            row_text=" ".join(str(v) for v in r.values() if v is not None)
            if TBD_PATTERNS.search(row_text): cnt+=1
        tbd[kind]=cnt
    low_conf=[pg.get('page') for pg in (ocr_report or []) if pg.get('conf',1.0)<0.8]
    return {"tables_found":len(tables),"schedules_found":found,"schedules_missing":missing,"tbd_counts":tbd,"low_conf_pages":low_conf}
