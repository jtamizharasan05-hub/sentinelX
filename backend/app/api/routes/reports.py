from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.ioc import IOCSearch
from app.services.report import build_report_pdf

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{search_id}")
def download_report(search_id: str, db: Session = Depends(get_db)):
    search = db.query(IOCSearch).filter(IOCSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Search not found.")

    pdf_bytes = build_report_pdf(search)
    filename = f"sentinelx-report-{search.ioc_type}-{search.id[:8]}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
