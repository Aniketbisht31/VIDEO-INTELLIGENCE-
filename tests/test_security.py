from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("supersafe-password")
    assert verify_password("supersafe-password", hashed) is True


def test_jwt_roundtrip() -> None:
    token = create_access_token("123")
    assert decode_access_token(token) == "123"
