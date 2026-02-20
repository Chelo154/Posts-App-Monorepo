from abc import ABC, abstractmethod

from domain.entities.account import Account


class AccountsRepository(ABC):
    @abstractmethod
    def find_by_email(self, email: str) -> Account | None: ...

    @abstractmethod
    def save(self, account: Account) -> None: ...
