from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination for all API endpoints.
    Default: 20 items per page, max 100.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    
    def get_paginated_response(self, data):
        return super().get_paginated_response(data)


class LargeResultsSetPagination(PageNumberPagination):
    """
    Pagination for large datasets (reports, exports).
    Default: 50 items per page, max 200.
    """
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200
