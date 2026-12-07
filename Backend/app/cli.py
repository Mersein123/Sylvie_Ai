import getpass

from sqlalchemy.exc import IntegrityError
from sqlalchemy import update
from pydantic import EmailStr, TypeAdapter, ValidationError

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.auth import AppUser
from app.models.chat import ChatSession


def bootstrap_admin() -> None:
    email_input = input("E-mail de l'administrateur initial: ").strip().lower()
    try:
        email = str(TypeAdapter(EmailStr).validate_python(email_input))
    except ValidationError as exc:
        raise SystemExit("Adresse e-mail invalide.") from exc
    password = getpass.getpass("Mot de passe (12 caractères minimum): ")
    confirmation = getpass.getpass("Confirmer le mot de passe: ")
    if len(password) < 12:
        raise SystemExit("Le mot de passe doit contenir au moins 12 caractères.")
    if password != confirmation:
        raise SystemExit("Les mots de passe ne correspondent pas.")

    db = SessionLocal()
    try:
        if db.query(AppUser).count():
            raise SystemExit(
                "Le bootstrap est désactivé : des utilisateurs existent déjà."
            )
        admin = AppUser(
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.execute(
            update(ChatSession)
            .where(ChatSession.user_id.is_(None))
            .values(user_id=str(admin.id))
        )
        db.commit()
        print(f"Administrateur initial créé pour {email}.")
    except IntegrityError as exc:
        db.rollback()
        raise SystemExit("Impossible de créer l'administrateur initial.") from exc
    finally:
        db.close()


if __name__ == "__main__":
    bootstrap_admin()
