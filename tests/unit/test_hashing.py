import pytest
from app.core.hashing import Argon2


pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "saved_password, password_attempt, expected",
    [
        pytest.param("correct", "correct", True, id="correct_password"),
        pytest.param("correct", "not_correct", False, id="incorrect_password"),
    ]                      
)
def test_verificar_roundtrip(saved_password, password_attempt, expected):
    hasher = Argon2()
    assert hasher.verificar(hash_guardado=hasher.hash(saved_password), password=password_attempt) is expected


@pytest.mark.parametrize(
    "corrupted_hash",
    [
        pytest.param("", id="empty"),
        pytest.param("not-a-hash", id="without-prefix"),
        pytest.param("$argon2id$v=19$m=65536,t=3,p=4$broken", id="broken")
    ]
)
def test_verificar_corrupt_hash_returns_false(corrupted_hash):
    assert Argon2().verificar(hash_guardado=corrupted_hash, password="secret") is False
