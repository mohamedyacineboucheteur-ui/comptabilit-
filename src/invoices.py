from decimal import Decimal
from typing import Optional

from src.ledger import EntryLine, JournalEntry, quantize_dzd


def calculate_tva_breakdown(amount_ht: Decimal, tva_rate: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """يحسب المبلغ خارج الرسم (HT)، مبلغ TVA، والمبلغ الإجمالي المتضمن للرسم (TTC)."""
    if amount_ht < 0 or tva_rate < 0:
        raise ValueError("المبلغ خارج الرسم ونسبة TVA لا يمكن أن يكونا سالبين")

    ht = quantize_dzd(amount_ht)
    tva = quantize_dzd(ht * tva_rate)
    ttc = quantize_dzd(ht + tva)
    return ht, tva, ttc


def create_purchase_entry(
    date: str,
    reference: str,
    description: str,
    amount_ht: Decimal,
    tva_rate: Decimal = Decimal("0.19"),
    target_account: str = "30",       # "30" للمخزون أو "600" للشراء المباشر أو "218" لتثبيت
    settlement_account: str = "401",  # "401" للموردين، "512" للبنك، "53" للصندوق
    tva_account: str = "4456",        # TVA قابل للاسترجاع
) -> JournalEntry:
    """ينشئ قيد شراء متوازن مع احتساب TVA وحساب المورد أو وسيلة الدفع."""
    ht, tva, ttc = calculate_tva_breakdown(amount_ht, tva_rate)

    lines = [
        EntryLine(account_code=target_account, debit=ht),
    ]
    if tva > Decimal("0.00"):
        lines.append(EntryLine(account_code=tva_account, debit=tva))

    lines.append(EntryLine(account_code=settlement_account, credit=ttc))

    return JournalEntry(
        date=date,
        reference=reference,
        description=description,
        lines=lines,
    )


def create_sale_entry(
    date: str,
    reference: str,
    description: str,
    amount_ht: Decimal,
    tva_rate: Decimal = Decimal("0.19"),
    revenue_account: str = "700",     # مبيعات البضائع / المنتجات
    settlement_account: str = "411",  # "411" للزبائن، "512" للبنك، "53" للصندوق
    tva_account: str = "4457",        # TVA محصل
    cogs_amount: Optional[Decimal] = None,
    cogs_account: str = "600",        # مشتريات بضاعة مباعة
    stock_account: str = "30",        # مخزونات البضائع
) -> JournalEntry:
    """ينشئ قيد بيع متوازن مع TVA، وإخراج المخزون وتكلفة البيع عند تحديدها."""
    ht, tva, ttc = calculate_tva_breakdown(amount_ht, tva_rate)

    lines = [
        EntryLine(account_code=settlement_account, debit=ttc),
        EntryLine(account_code=revenue_account, credit=ht),
    ]
    if tva > Decimal("0.00"):
        lines.append(EntryLine(account_code=tva_account, credit=tva))

    if cogs_amount is not None:
        if cogs_amount < 0:
            raise ValueError("تكلفة البضاعة المباعة لا يمكن أن تكون سالبة")
        cogs = quantize_dzd(cogs_amount)
        if cogs > Decimal("0.00"):
            lines.append(EntryLine(account_code=cogs_account, debit=cogs))
            lines.append(EntryLine(account_code=stock_account, credit=cogs))

    return JournalEntry(
        date=date,
        reference=reference,
        description=description,
        lines=lines,
    )


def create_settlement_entry(
    date: str,
    reference: str,
    description: str,
    amount: Decimal,
    party_account: str,     # "401" لتسديد مورد أو "411" لتحصيل من زبون
    cash_account: str = "512",  # "512" للبنك أو "53" للصندوق
    is_payment_to_supplier: bool = True,
) -> JournalEntry:
    """ينشئ قيد تسوية (دفع لمورد أو تحصيل من زبون)."""
    if amount <= Decimal("0.00"):
        raise ValueError("مبلغ التسوية يجب أن يكون أكبر من الصفر")

    val = quantize_dzd(amount)

    if is_payment_to_supplier:
        # تسديد مورد: المدين 401 والدائن 512/53
        lines = [
            EntryLine(account_code=party_account, debit=val),
            EntryLine(account_code=cash_account, credit=val),
        ]
    else:
        # تحصيل من زبون: المدين 512/53 والدائن 411
        lines = [
            EntryLine(account_code=cash_account, debit=val),
            EntryLine(account_code=party_account, credit=val),
        ]

    return JournalEntry(
        date=date,
        reference=reference,
        description=description,
        lines=lines,
    )
