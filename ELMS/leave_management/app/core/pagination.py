from pydantic import BaseModel


class PaginationParams(BaseModel):
    page: int = 1
    size: int = 10

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PaginatedResponse(BaseModel):
    page: int
    size: int
    total: int
    items: list


def build_page(items: list, total: int, page: int, size: int) -> dict:
    return {"page": page, "size": size, "total": total, "items": items}
