from django.core.paginator import Page, Paginator
from django.db.models import QuerySet

from team_finder.constants import DEFAULT_PAGE_SIZE


def get_paginated_page(
    queryset: QuerySet, page_number: str | int | None, per_page: int = DEFAULT_PAGE_SIZE
) -> Page:
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(page_number)
