from decimal import Decimal
import pytest

from src.coa_scf import SCF_ACCOUNTS
from src.ledger import AccountingLedger, EntryLine, JournalEntry
from src.reports import generate_balance_sheet, generate_income_statement


def test_balanced_entries_and_reports():
    ledger = AccountingLedger(SCF_ACCOUNTS)

    ledger.add_entry(JournalEntry(
        date="2026-12-01",
        reference="JRN-001",
        description="تأسيس رأس المال في البنك",
        lines=[
            EntryLine("512", debit=Decimal("500000.00")),
            EntryLine("101", credit=Decimal("500000.00")),
        ],
    ))

    ledger.add_entry(JournalEntry(
        date="2026-12-02",
        reference="JRN-002",
        description="بيع بضاعة وتكلفة البيع",
        lines=[
            EntryLine("512", debit=Decimal("100000.00")),
            EntryLine("700", credit=Decimal("100000.00")),
        ],
    ))

    ledger.add_entry(JournalEntry(
        date="2026-12-02",
        reference="JRN-003",
        description="إثبات تكلفة البضاعة المباعة",
        lines=[
            EntryLine("600", debit=Decimal("60000.00")),
            EntryLine("30", credit=Decimal("60000.00")),
        ],
    ))

    income = generate_income_statement(ledger)
    balance = generate_balance_sheet(ledger)

    assert income["net_result"] == Decimal("40000.00")
    assert balance["is_balanced"] is True


def test_unbalanced_entry_raises_error():
    ledger = AccountingLedger(SCF_ACCOUNTS)
    with pytest.raises(ValueError):
        ledger.add_entry(JournalEntry(
            date="2026-12-01",
            reference="JRN-ERR",
            description="قيد غير متوازن",
            lines=[
                EntryLine("512", debit=Decimal("1000.00")),
                EntryLine("101", credit=Decimal("900.00")),
            ],
        ))
