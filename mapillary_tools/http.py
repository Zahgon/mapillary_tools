# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import logging
import ssl
import sys
import typing as T
from json import dumps

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

import requests
from requests.adapters import HTTPAdapter


LOG = logging.getLogger(__name__)


class HTTPSystemCertsAdapter(HTTPAdapter):
    """
    This adapter uses the system's certificate store instead of the certifi module.

    The implementation is based on the project https://pypi.org/project/pip-system-certs/,
    which has a system-wide effect.
    """

    def init_poolmanager(self, *args, **kwargs):
        pass

    def cert_verify(self, *args, **kwargs):
        pass


class Session(requests.Session):
    # NOTE: This is a global flag that affects all Session instances
    USE_SYSTEM_CERTS: T.ClassVar[bool] = False
    # Instance variables
    disable_logging_request: bool = False
    disable_logging_response: bool = False
    # Avoid mounting twice
    _mounted: bool = False

    @override
    def request(self, method: str | bytes, url: str | bytes, *args, **kwargs):
        pass

    def _log_debug_request(self, method: str | bytes, url: str | bytes, **kwargs):
        pass

    def _log_debug_response(self, resp: requests.Response):
        pass


def readable_http_error(ex: requests.HTTPError) -> str:
    return readable_http_response(ex.response)


def readable_http_response(resp: requests.Response) -> str:
    return f"{resp.request.method} {resp.url} => {resp.status_code} {resp.reason}: {str(_truncate_response_content(resp))}"


@T.overload
def _truncate(s: bytes, limit: int = 256) -> bytes | str: ...


@T.overload
def _truncate(s: str, limit: int = 256) -> str: ...


def _truncate(s, limit=256):
    if limit < len(s):
        if isinstance(s, bytes):
            try:
                s = s.decode("utf-8")
            except UnicodeDecodeError:
                pass
        remaining = len(s) - limit
        if isinstance(s, bytes):
            return s[:limit] + f"...({remaining} bytes truncated)".encode("utf-8")
        else:
            return str(s[:limit]) + f"...({remaining} chars truncated)"
    else:
        return s


def _sanitize(headers: T.Mapping[T.Any, T.Any]) -> T.Mapping[T.Any, T.Any]:
    new_headers = {}

    for k, v in headers.items():
        if k.lower() in [
            "authorization",
            "cookie",
            "x-fb-access-token",
            "access-token",
            "access_token",
            "password",
            "user_upload_token",
        ]:
            new_headers[k] = "[REDACTED]"
        else:
            if isinstance(v, (str, bytes)):
                new_headers[k] = T.cast(T.Any, _truncate(v))
            else:
                new_headers[k] = v

    return new_headers


def _truncate_response_content(resp: requests.Response) -> str | bytes:
    try:
        json_data = resp.json()
    except requests.JSONDecodeError:
        if resp.content is not None:
            data = _truncate(resp.content)
        else:
            data = ""
    else:
        if isinstance(json_data, dict):
            data = _truncate(dumps(_sanitize(json_data)))
        else:
            data = _truncate(str(json_data))

    if isinstance(data, bytes):
        return data.replace(b"\n", b"\\n")

    elif isinstance(data, str):
        return data.replace("\n", "\\n")

    return data
