from typing import Any, List, Optional

from requests import Request, Response
from openhound_azure_devops.utils.debugging import info_json,info 


from dlt.sources.helpers.rest_client.paginators import BaseReferencePaginator


class ContinuationTokenPaginator(BaseReferencePaginator):
    def __init__(
        self,
        token_response_header: str = "X-MS-ContinuationToken",
        token_query_param: str = "continuationToken",
    ) -> None:
        super().__init__()
        self.token_response_header = token_response_header
        self.token_query_param = token_query_param

    def update_state(
        self, response: Response, data: Optional[List[Any]] = None
    ) -> None:
        self._next_reference = response.headers.get(self.token_response_header)


    def update_request(self, request: Request) -> None:
        if self._next_reference:
            if request.params is None:
                request.params = {}
            request.params[self.token_query_param] = self._next_reference