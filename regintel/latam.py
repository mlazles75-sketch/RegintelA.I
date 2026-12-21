"""Latin America and emerging markets: which signals and filings belong on the LATAM & EM desk."""

from regintel.scoring import has_word

# Countries, regions and sovereign-debt words, used to tag rules and press releases.
LATAM_WORDS = ["latin america", "south america", "central america", "caribbean", "emerging market",
               "sovereign", "mexico", "mexican", "brazil", "brazilian", "argentina", "argentine", "chile",
               "chilean", "colombia", "colombian", "peru", "peruvian", "ecuador", "ecuadorian", "venezuela",
               "venezuelan", "cuba", "cuban", "panama", "panamanian", "uruguay", "paraguay", "bolivia",
               "costa rica", "dominican republic", "guatemala", "el salvador", "honduras", "nicaragua",
               "jamaica"]

# "New Mexico" is a U.S. state, so it is taken out before matching "mexico".
NOT_LATAM = ["new mexico"]

# Extra hints found in EDGAR company names: Spanish and Portuguese spellings and legal forms.
# Names are compared with the dots taken out, so "S.A.B. de C.V." matches "sab de cv".
LATAM_NAME_HINTS = [w for w in LATAM_WORDS if w != "sovereign"] + ["brasil", "brasileiro", "brasileira", "mexicana", "mexicanos", "latam",
                                  "andina", "sab de cv", "de cv", "ltda"]


def is_latam(company: str) -> bool:
    """True if an EDGAR company name looks Latin American,
    e.g. 'America Movil SAB de CV', 'Petroleo Brasileiro SA' or 'Republic of Chile'."""
    name = " ".join((company or "").lower().replace(".", "").replace(",", " ").split())
    for phrase in NOT_LATAM:
        name = name.replace(phrase, " ")
    return any(has_word(name, w) for w in LATAM_NAME_HINTS)
