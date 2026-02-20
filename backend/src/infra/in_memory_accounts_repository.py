from app.interfaces.accounts_repository import AccountsRepository
from domain.entities.account import Account


class InMemoryAccountsRepository(AccountsRepository):
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}

    def find_by_email(self, email: str) -> Account | None:
        return self._accounts.get(email)

    def save(self, account: Account) -> None:
        self._accounts[str(account.email)] = account
