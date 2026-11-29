
from modules.auth import (
    hash_password,
    verify_password
)


def test_password_hash():

    password = "ExamplePassword123"

    hashed = hash_password(password)

    assert hashed != password

    assert verify_password(
        password, hashed
    )

    assert not verify_password(
        "WrongPassword", hashed
    )


def test_random_salt():

    assert (
        hash_password("ExamplePassword123")
        !=
        hash_password("ExamplePassword123")
    )
