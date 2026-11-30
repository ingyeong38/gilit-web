"""모든 응답에 붙이는 보안 헤더 (API, 정적 파일, 403·404 등 오류 응답 포함).

순수 ASGI 미들웨어라 스트리밍·정적 파일 응답도 감싸고, factory에서 가장 나중에(가장 바깥에) 붙여
출처 검사(403)·CORS 응답에도 헤더가 실린다. 처리하지 못한 예외의 500 응답은 Starlette의
ServerErrorMiddleware가 이 미들웨어보다 바깥에서 만들므로 errors.py의 핸들러가 직접 붙인다.

CSP는 카카오맵 등 외부 스크립트 허용 목록을 정한 뒤 따로 넣는다 (아직 없음).
"""

from collections.abc import MutableMapping

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    # 브라우저는 https 응답의 HSTS만 따른다. 로컬 http에서는 무시되므로 항상 보내도 된다.
    "Strict-Transport-Security": "max-age=31536000",
}


def apply_security_headers(headers: MutableMapping[str, str]) -> None:
    """이미 있는 값은 덮어쓰지 않는다 (개별 응답이 더 엄격한 값을 정했을 수 있다)."""
    for name, value in SECURITY_HEADERS.items():
        if name not in headers:
            headers[name] = value


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                apply_security_headers(MutableHeaders(scope=message))
            await send(message)

        await self.app(scope, receive, send_with_headers)
