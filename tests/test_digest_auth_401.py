from unittest.mock import MagicMock

import requests
from requests.auth import HTTPDigestAuth


def _make_401_response(www_authenticate):
    req = requests.Request("GET", "https://example.invalid/protected").prepare()
    resp = requests.Response()
    resp.status_code = 401
    resp.headers["www-authenticate"] = www_authenticate
    resp._content = b""
    resp.request = req
    resp.connection = MagicMock()
    return resp


def test_handle_401_ignores_basic_realm_containing_digest():
    auth = HTTPDigestAuth("user", "pass")
    resp = _make_401_response('Basic realm="my-digest-service"')
    auth(resp.request)

    out = auth.handle_401(resp)

    assert out is resp
    resp.connection.send.assert_not_called()


def test_handle_401_ignores_digest_challenge_missing_realm_or_nonce():
    auth = HTTPDigestAuth("user", "pass")
    resp = _make_401_response('Digest qop="auth"')
    auth(resp.request)

    out = auth.handle_401(resp)

    assert out is resp
    resp.connection.send.assert_not_called()


def test_handle_401_retries_valid_digest_challenge():
    auth = HTTPDigestAuth("user", "pass")
    resp = _make_401_response('Digest realm="example", nonce="abc123", qop="auth"')
    auth(resp.request)
    retry_resp = requests.Response()
    retry_resp.status_code = 200
    resp.connection.send.return_value = retry_resp

    out = auth.handle_401(resp)

    assert out is retry_resp
    resp.connection.send.assert_called_once()
    sent_req = resp.connection.send.call_args[0][0]
    assert sent_req.headers["Authorization"].startswith("Digest ")
