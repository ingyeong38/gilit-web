"""보안 응답 헤더와 API 문서 공개 설정 (ENABLE_DOCS)."""

from pathlib import Path

import pytest
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient

from app.api.factory import create_app
from app.api.security_headers import SECURITY_HEADERS
from app.config import Settings
from app.departure import MockRouteProvider
from tests.conftest import NOW

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

EXPECTED = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000",
}


def make_app(**settings):
    return create_app(Settings(**settings), MockRouteProvider(), clock=lambda: NOW)


def assert_security_headers(response):
    for name, value in EXPECTED.items():
        assert response.headers.get(name) == value, name


def test_expected_header_values():
    assert SECURITY_HEADERS == EXPECTED


# --- 보안 헤더 ---


def test_headers_on_ok_response():
    response = TestClient(make_app()).get("/health")

    assert response.status_code == 200
    assert_security_headers(response)


def test_headers_on_404():
    response = TestClient(make_app()).get("/api/no-such-endpoint")

    assert response.status_code == 404
    assert_security_headers(response)


def test_headers_on_origin_check_403():
    response = TestClient(make_app()).post("/api/auth/logout", headers={"Origin": "https://evil.example"})

    assert response.status_code == 403
    assert_security_headers(response)


def test_headers_on_401():
    response = TestClient(make_app()).get("/api/favorites")

    assert response.status_code == 401
    assert_security_headers(response)


def test_headers_on_cors_preflight():
    response = TestClient(make_app()).options(
        "/api/departure",
        headers={"Origin": "http://localhost:8000", "Access-Control-Request-Method": "POST"},
    )

    assert_security_headers(response)


def test_headers_on_unexpected_500():
    app = make_app()

    @app.get("/boom")
    def boom():
        raise RuntimeError("내부 오류")

    response = TestClient(app, raise_server_exceptions=False).get("/boom")

    assert response.status_code == 500
    assert "내부 오류" not in response.text
    assert_security_headers(response)


@pytest.mark.parametrize("path", ["/", "/pages/mypage.html", "/js/utils.js", "/css/no-such-file.css"])
def test_headers_on_static_files(path):
    # main.py와 같은 방식으로 frontend/를 붙인다 (main.py는 import하면 .env를 읽으므로 쓰지 않는다).
    app = make_app()
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

    response = TestClient(app).get(path)

    assert response.status_code == (404 if "no-such" in path else 200)
    assert_security_headers(response)


def test_existing_header_is_not_overwritten():
    app = make_app()

    @app.get("/framed")
    def framed():
        from fastapi.responses import PlainTextResponse

        return PlainTextResponse("ok", headers={"X-Frame-Options": "SAMEORIGIN"})

    response = TestClient(app).get("/framed")

    assert response.headers["X-Frame-Options"] == "SAMEORIGIN"
    assert response.headers["X-Content-Type-Options"] == "nosniff"


# --- API 문서 ---

DOC_PATHS = ["/docs", "/redoc", "/openapi.json"]


def test_docs_disabled_by_default():
    assert Settings().enable_docs is False
    assert Settings.from_env({}).enable_docs is False


@pytest.mark.parametrize("path", DOC_PATHS)
def test_docs_paths_404_when_disabled(path):
    response = TestClient(make_app()).get(path)

    assert response.status_code == 404
    assert_security_headers(response)


@pytest.mark.parametrize("path", DOC_PATHS)
def test_docs_paths_open_when_enabled(path):
    response = TestClient(make_app(enable_docs=True)).get(path)

    assert response.status_code == 200


def test_disabled_docs_fall_through_to_static_404():
    # 문서가 꺼져 있으면 /docs도 정적 파일 마운트로 넘어가 404가 된다 (frontend/에 docs가 없다).
    app = make_app()
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

    assert TestClient(app).get("/openapi.json").status_code == 404


@pytest.mark.parametrize(
    ("value", "expected"),
    [("", False), ("true", True), ("false", False), ("1", True), ("0", False)],
)
def test_enable_docs_env(value, expected):
    assert Settings.from_env({"ENABLE_DOCS": value}).enable_docs is expected


def test_enable_docs_env_rejects_garbage():
    with pytest.raises(ValueError, match="ENABLE_DOCS"):
        Settings.from_env({"ENABLE_DOCS": "maybe"})
