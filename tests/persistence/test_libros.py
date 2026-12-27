import pytest
from sqlalchemy.exc import IntegrityError
from app.libros.models import Libro, Tipo
from app.libros.repository import LibroRepositorio


pytestmark = pytest.mark.persistence


def test_guardar_public_with_isbn_happy_path(db_session, user_create):
    #arrange
    user = user_create() 
    repo = LibroRepositorio(session=db_session) 
    valid_book = Libro(tipo=Tipo.PUBLICO, isbn="not-null", titulo="test", id_creador=user.id)

    # act
    saved_book = repo.guardar(libro=valid_book)

    # assert
    assert saved_book.id is not None
    assert saved_book.isbn == valid_book.isbn


def test_guardar_public_without_isbn_integrity_error(db_session, user_create):
    #arrange 
    user = user_create()
    book = Libro(tipo=Tipo.PUBLICO, isbn=None, id_creador=user.id, titulo="test")
    repo = LibroRepositorio(session=db_session) 

    # act and assert
    with pytest.raises(IntegrityError) as exc:
        repo.guardar(libro=book)
    assert exc.value.orig.diag.constraint_name == "CK_non_null_tipo_publico"


def test_listar_por_creador_excludes_others_books(db_session, user_create, book_create):
    # arrange
    # - create two users
    user_A = user_create()
    user_B = user_create()

    # - create books for users
    repo = LibroRepositorio(session=db_session)
    book_user_A_public = book_create(tipo=Tipo.PUBLICO, id_creador=user_A.id)
    book_user_A_private = book_create(id_creador=user_A.id)
    book_create(id_creador=user_B.id)

    db_session.expire_all() # query the db, not sqlalchemy identity map (clearing RAM)

    # act 
    # - query the db for user A books
    user_A_books = repo.listar_por_creador(id_creador=user_A.id)

    # assert
    # - returned book is the same as created book
    assert user_A_books is not None
    assert {b.id for b in user_A_books} == {book_user_A_public.id, book_user_A_private.id}


def test_guardar_public_with_repeated_isbn_error(db_session, user_create):
    # arrange
    user = user_create()
    book_A = Libro(tipo=Tipo.PUBLICO, id_creador=user.id, isbn="test_repeated", titulo="test")
    book_B = Libro(tipo=Tipo.PUBLICO, id_creador=user.id, isbn="test_repeated", titulo="test")

    repo = LibroRepositorio(session=db_session)
    repo.guardar(libro=book_A)

    with pytest.raises(IntegrityError) as exc:
        repo.guardar(libro=book_B)
    assert exc.value.orig.diag.constraint_name == "idx_unico_isbn_publico"