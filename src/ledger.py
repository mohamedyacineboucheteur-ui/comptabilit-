from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List

from src.coa_scf import Account


def quantize_dzd(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class EntryLine:
    account_code: str
    debit: Decimal = Decimal("0.00")
    credit: Decimal = Decimal("0.00")


@dataclass
class JournalEntry:
    date: str
    reference: str
    description: str
    lines: List[EntryLine]


class AccountingLedger:
    def __init__(self, accounts: Dict[str, Account]):
        self.accounts = accounts
        self.entries: List[JournalEntry] = []

    def add_entry(self, entry: JournalEntry) -> None:
        if not entry.lines:
            raise ValueError("يجب أن يحتوي القيد المحاسبي على سطر واحد على الأقل")

        total_debit = quantize_dzd(sum((quantize_dzd(line.debit) for line in entry.lines), Decimal("0.00")))
        total_credit = quantize_dzd(sum((quantize_dzd(line.credit) for line in entry.lines), Decimal("0.00")))

        if total_debit != total_credit:
            raise ValueError(
                f"القيد غير متوازن ({entry.reference}): المدين {total_debit} لا يساوي الدائن {total_credit}"
            )

        for line in entry.lines:
            if line.account_code not in self.accounts:
                raise KeyError(f"رقم الحساب غير موجود في خطة الحسابات: {line.account_code}")
            if line.debit < 0 or line.credit < 0:
                raise ValueError("المبالغ المحاسبية لا يمكن أن تكون سالبة")

        self.entries.append(entry)

    def get_account_balances(self) -> Dict[str, Decimal]:
        raw_debit: Dict[str, Decimal] = {code: Decimal("0.00") for code in self.accounts}
        raw_credit: Dict[str, Decimal] = {code: Decimal("0.00") for code in self.accounts}

        for entry in self.entries:
            for line in entry.lines:
                raw_debit[line.account_code] += quantize_dzd(line.debit)
                raw_credit[line.account_code] += quantize_dzd(line.credit)

        balances: Dict[str, Decimal] = {}
        for code, acc in self.accounts.items():
            d = raw_debit[code]
            c = raw_credit[code]
            if acc.side in ("ACTIF", "CHARGE"):
                balances[code] = quantize_dzd(d - c)
            else:
                balances[code] = quantize_dzd(c - d)

        return balances
