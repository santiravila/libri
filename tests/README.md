# Running tests

The suite is split into layers:

- **Unit tests** check one class or function, with hand-written fakes for everything it depends on.
- **API tests** send HTTP requests through FastAPI's `TestClient`, and replace services with `app.dependency_overrides`.

**Neither layer needs a database**, and neither can reach one by accident.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs the runtime requirements plus `pytest`. You don't need a `.env` file, and the Postgres container doesn't need to be running.

## Commands

```bash
pytest                    # whole suite
pytest tests/unit         # unit tests only
pytest tests/api          # API tests only
pytest -v                 # one line per test, including parametrized case ids
pytest tests/api/test_auth.py::test_auth_invalid_credentials_401   # a single test
pytest -k ownership       # tests whose name matches an expression
```

## Why no database is needed

`tests/conftest.py` sets `DATABASE_URL` to an unusable address (`localhost:0`) **before anything imports `app`**. `Settings()` reads the environment once, when it's first imported, so this assignment has to stay at the top of the file, above every import that touches `app.*`.

The result is that any test that reaches the real database by mistake, such as an API test missing an override, **fails loudly with a connection error**. It can't quietly read or write your dev data. `tests/test_safety_net.py` checks that this guard is in place.

## Layout

| Path | What lives there |
|---|---|
| `tests/conftest.py` | The `DATABASE_URL` guard, plus fixtures shared by both layers: fakes, real services built on fakes, and the `crear_usuario` factory |
| `tests/fakes.py` | Hand-written fakes (`FakeHasher`, `UsuarioFakeRepo`, `BitacoraFakeRepo`, `LibroFakeService`, `FakeSession`, ...) |
| `tests/unit/` | Service logic, model validators and the real `Argon2` strategy |
| `tests/api/conftest.py` | `client` (a `TestClient` that clears `dependency_overrides` after every test) and `login_as` (makes a given user the logged-in user) |
| `tests/api/` | Routing, auth (401), ownership (403), validation (422), exception handlers and response contracts |

## Conventions

- **Fakes, not mocks.** Test doubles are small classes in `tests/fakes.py` that implement only the methods the code under test calls. `unittest.mock` isn't used.
- **Fixtures live as close to their users as possible.** If only one file uses a fixture, it stays in that file. If both layers use it, it moves to `tests/conftest.py`.
- **Overrides are always cleaned up.** Never call `app.dependency_overrides.clear()` inside a test. The `client` fixture does it in teardown, which also runs when a test fails.
- **Arrange skips the code under test.** Factories and fakes put state straight into the fake repos, so a bug in one service method doesn't break the tests for another.

Persistence tests against a real Postgres (`legre_test`) aren't part of the suite yet.
