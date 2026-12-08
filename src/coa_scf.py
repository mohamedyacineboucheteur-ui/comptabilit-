from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class Account:
    code: str
    name_ar: str
    name_fr: str
    statement: str  # "BILAN" أو "RESULTAT"
    side: str       # "ACTIF" أو "PASSIF" للميزانية، و"CHARGE" أو "PRODUIT" للنتيجة


SCF_ACCOUNTS: Dict[str, Account] = {
    "101": Account("101", "رأس المال الصادر / رأس المال", "Capital émis / Capital", "BILAN", "PASSIF"),
    "218": Account("218", "تثبيتات عينية أخرى", "Autres immobilisations corporelles", "BILAN", "ACTIF"),
    "30": Account("30", "مخزونات البضائع", "Stocks de marchandises", "BILAN", "ACTIF"),
    "401": Account("401", "موردو المخزونات والخدمات", "Fournisseurs de stocks et services", "BILAN", "PASSIF"),
    "411": Account("411", "الزبائن والحسابات الملحقة", "Clients et comptes rattachés", "BILAN", "ACTIF"),
    "4456": Account("4456", "الرسم على القيمة المضافة القابل للاسترجاع", "TVA déductible", "BILAN", "ACTIF"),
    "4457": Account("4457", "الرسم على القيمة المضافة المحصل", "TVA collectée", "BILAN", "PASSIF"),
    "512": Account("512", "البنوك والحسابات الجارية", "Banques comptes courants", "BILAN", "ACTIF"),
    "53": Account("53", "الصندوق", "Caisse", "BILAN", "ACTIF"),
    "600": Account("600", "مشتريات البضائع المبيعة", "Achats de marchandises vendues", "RESULTAT", "CHARGE"),
    "700": Account("700", "مبيعات البضائع", "Ventes de marchandises", "RESULTAT", "PRODUIT"),
}
