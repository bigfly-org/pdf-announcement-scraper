"""Export utilities for generating CSV and Excel files."""

import csv
import io
from typing import Any, Dict, List

from backend.utils.logger import logger


def export_to_csv(announcements: List[Dict[str, Any]], output_path: str = None) -> str:
    """Export announcements to CSV format.

    Args:
        announcements: List of announcement dicts.
        output_path: Optional file path. If None, returns CSV string.

    Returns:
        CSV content as string (if output_path is None), or the output_path.
    """
    fieldnames = [
        "id",
        "title",
        "stock_code",
        "stock_name",
        "publish_date",
        "announcement_type",
        "pdf_url",
        "source_type",
        "fetch_time",
    ]

    # Chinese column headers for readability
    header_mapping = {
        "id": "ID",
        "title": "公告标题",
        "stock_code": "股票代码",
        "stock_name": "股票名称",
        "publish_date": "发布日期",
        "announcement_type": "公告类型",
        "pdf_url": "PDF链接",
        "source_type": "数据源",
        "fetch_time": "获取时间",
    }

    if output_path:
        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            # Write Chinese headers
            writer.writerow(header_mapping)
            writer.writerows(announcements)
        logger.info(f"Exported {len(announcements)} announcements to {output_path}")
        return output_path
    else:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writerow(header_mapping)
        writer.writerows(announcements)
        content = output.getvalue()
        output.close()
        return content


def export_to_excel(announcements: List[Dict[str, Any]], output_path: str) -> str:
    """Export announcements to Excel format (optional feature).

    Args:
        announcements: List of announcement dicts.
        output_path: File path for the Excel file.

    Returns:
        The output_path.
    """
    try:
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "公告查询结果"

        # Headers
        headers = ["ID", "公告标题", "股票代码", "股票名称", "发布日期", "公告类型", "PDF链接", "数据源", "获取时间"]
        ws.append(headers)

        # Data rows
        for ann in announcements:
            ws.append([
                ann.get("id", ""),
                ann.get("title", ""),
                ann.get("stock_code", ""),
                ann.get("stock_name", ""),
                ann.get("publish_date", ""),
                ann.get("announcement_type", ""),
                ann.get("pdf_url", ""),
                ann.get("source_type", ""),
                ann.get("fetch_time", ""),
            ])

        wb.save(output_path)
        logger.info(f"Exported {len(announcements)} announcements to Excel: {output_path}")
        return output_path
    except ImportError:
        raise ImportError("openpyxl is required for Excel export. Install with: pip install openpyxl")
