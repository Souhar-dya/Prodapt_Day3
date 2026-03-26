from typing import Any


def build_asset_query(status: str | None = None, search: str | None = None, department_id: str | None = None) -> dict[str, Any]:
    query: dict[str, Any] = {"is_deleted": {"$ne": True}}
    if status:
        query["status"] = status
    if search:
        query["asset_tag"] = {"$regex": search, "$options": "i"}
    if department_id:
        query["department_id"] = department_id
    return query


def parse_sort(sort_by: str = "created_at", order: str = "desc") -> list[tuple[str, int]]:
    sort_order = -1 if order.lower() == "desc" else 1
    return [(sort_by, sort_order)]


def build_pagination_meta(total: int, page: int, size: int) -> dict[str, int]:
    return {
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }
