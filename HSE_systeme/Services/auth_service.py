from typing import Optional

from Models import UtilisateurDTO
from Services.protocols import IAuthRepository
from Services.utils import hash_password


class AuthService:
    def __init__(self, repository: IAuthRepository) -> None:
        self._repository = repository
        self._current_user: Optional[UtilisateurDTO] = None

    def login(self, username: str, password: str) -> bool:
        password_hash = hash_password(password)
        user = self._repository.authenticate(username, password_hash)
        if user is None:
            return False
        self._current_user = user
        return True

    def logout(self) -> None:
        self._current_user = None

    @property
    def current_user(self) -> Optional[UtilisateurDTO]:
        return self._current_user

    def list_users(self) -> list[UtilisateurDTO]:
        return self._repository.get_all_users()

    def get_user_by_id(self, user_id: int) -> Optional[UtilisateurDTO]:
        return self._repository.get_by_id(user_id)

    def create_user(self, username: str, password: str, id_employe: int, role: str) -> tuple[bool, str]:
        if not username.strip():
            return False, "Le nom d'utilisateur est obligatoire."
        if not password.strip():
            return False, "Le mot de passe est obligatoire."
        user = UtilisateurDTO(
            id_user=None,
            username=username.strip(),
            mot_de_passe_hash=hash_password(password),
            id_employe=id_employe,
            role=role,
        )
        try:
            self._repository.save_user(user)
            return True, "Utilisateur créé."
        except Exception:
            return False, "Ce nom d'utilisateur existe déjà."

    def update_user(self, user_id: int, username: str | None = None, password: str | None = None,
                    id_employe: int | None = None, role: str | None = None) -> tuple[bool, str]:
        target = self._repository.get_by_id(user_id)
        if not target:
            return False, "Utilisateur introuvable."

        if role is not None and target.role == "admin":
            return False, "Impossible de modifier le rôle d'un administrateur."

        new_username = username if username is not None else target.username
        new_hash = hash_password(password) if password else target.mot_de_passe_hash
        new_id_employe = id_employe if id_employe is not None else target.id_employe
        new_role = role if role is not None else target.role

        updated = UtilisateurDTO(
            id_user=user_id,
            username=new_username,
            mot_de_passe_hash=new_hash,
            id_employe=new_id_employe,
            role=new_role,
        )
        try:
            self._repository.save_user(updated)
            return True, "Utilisateur mis à jour."
        except Exception:
            return False, "Ce nom d'utilisateur existe déjà."

    def delete_user(self, user_id: int) -> tuple[bool, str]:
        if self._current_user and self._current_user.id_user == user_id:
            return False, "Vous ne pouvez pas supprimer votre propre compte."

        target = self._repository.get_by_id(user_id)
        if not target:
            return False, "Utilisateur introuvable."

        if target.role == "admin" and self._repository.count_admins() <= 1:
            return False, "Impossible de supprimer le dernier administrateur."

        self._repository.delete_user(user_id)
        return True, "Utilisateur supprimé."

    def can_access(self, *roles: str) -> bool:
        if self._current_user is None:
            return False
        if self._current_user.role == "admin":
            return True
        return self._current_user.role in roles
