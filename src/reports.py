from decimal import Decimal
from typing import Dict

from src.ledger import AccountingLedger, quantize_dzd


def generate_income_statement(ledger: AccountingLedger) -> Dict[str, object]:
    balances = ledger.get_account_balances()
    produits: Dict[str, Decimal] = {}
    charges: Dict[str, Decimal] = {}

    for code, acc in ledger.accounts.items():
        if acc.statement == "RESULTAT":
            label = f"{code} - {acc.name_ar}"
            if acc.side == "PRODUIT":
                produits[label] = balances[code]
            elif acc.side == "CHARGE":
                charges[label] = balances[code]

    total_produits = quantize_dzd(sum(produits.values(), Decimal("0.00")))
    total_charges = quantize_dzd(sum(charges.values(), Decimal("0.00")))
    net_result = quantize_dzd(total_produits - total_charges)

    return {
        "produits": produits,
        "total_produits": total_produits,
        "charges": charges,
        "total_charges": total_charges,
        "net_result": net_result,
    }


def generate_balance_sheet(ledger: AccountingLedger) -> Dict[str, object]:
    balances = ledger.get_account_balances()
    income = generate_income_statement(ledger)
    net_result = Decimal(str(income["net_result"]))

    actif: Dict[str, Decimal] = {}
    passif: Dict[str, Decimal] = {}

    for code, acc in ledger.accounts.items():
        if acc.statement == "BILAN":
            label = f"{code} - {acc.name_ar}"
            if acc.side == "ACTIF":
                actif[label] = balances[code]
            elif acc.side == "PASSIF":
                passif[label] = balances[code]

    passif["120 / 129 - نتيجة الدورة"] = net_result

    total_actif = quantize_dzd(sum(actif.values(), Decimal("0.00")))
    total_passif = quantize_dzd(sum(passif.values(), Decimal("0.00")))

    return {
        "actif": actif,
        "total_actif": total_actif,
        "passif": passif,
        "total_passif": total_passif,
        "is_balanced": total_actif == total_passif,
    }
