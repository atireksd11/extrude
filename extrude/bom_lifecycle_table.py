"""Dated, exact-MPN evidence for the BOM lifecycle check."""

from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType
from typing import Literal

TABLE_VERSION = "2026-12-05-cycle-3"
READ_DATE = "2026-12-05"
Status = Literal["EOL", "Obsolete", "NRND", "Active", "unknown"]


@dataclass(frozen=True)
class ReferencePrice:
    source: str
    read_date: str
    breaks_usd: tuple[tuple[int, Decimal], ...]


@dataclass(frozen=True)
class Entry:
    mpn: str
    status: Status
    manufacturer: str = ""
    description: str = ""
    package: str = ""
    source: str = ""
    read_date: str = READ_DATE
    last_time_buy: str | None = None
    successor: str | None = None
    migration_note: str = ""
    value: float | None = None
    tolerance: float = 0.0
    value_kind: str = ""
    lead_weeks: int | None = None
    notice_date: str | None = None
    reference_price: ReferencePrice | None = None


TABLE = MappingProxyType({entry.mpn: entry for entry in (
    Entry("Z84C0006PEG", "EOL", "Zilog (Littelfuse)", "8-bit CPU, 40-pin DIP", "DIP-40",
          "https://www.mouser.com/PCN/Littelfuse_PCN_Z84C00.pdf",
          last_time_buy="2024-06-14", successor="no verified successor — redesign required",
          notice_date="2024-04-15"),
    Entry("FT232BM", "Obsolete", "FTDI", "USB-UART, 32-LQFP", "LQFP-32",
          "https://www.digikey.com/en/products/detail/ftdi-future-technology-devices-international-ltd/FT232BM-TRAY/8593013",
          successor="FT232R series (FT232RL / FT232RQ)"),
    Entry("ATMEGA328P-AU", "NRND", "Microchip", "8-bit AVR MCU, 32 KB flash, 20 MHz, 32-TQFP",
          "TQFP-32", "https://www.microchip.com/en-us/product/ATmega328P",
          successor="ATMEGA328PB-AU",
          migration_note="not a drop-in — signature, pin and crystal differences; engineering review required "
                         "(signature 1E 95 16, pins 3/6 reassigned, no full-swing crystal; Microchip AT15007)",
          reference_price=ReferencePrice(
              "https://www.findchips.com/search/ATMEGA328P-AU", "2026-06-23",
              ((1000, Decimal("2.03")), (5000, Decimal("1.93"))))),
    Entry("CRCW060310K0FKEA", "Active", "Vishay", "10.0 kΩ ±1%, 0.1 W", "0603",
          "https://www.vishay.com/docs/20035/dcrcwe3.pdf", value=10_000, tolerance=.01,
          value_kind="resistance"),
    Entry("GRM155R71H103KA88D", "Active", "Murata", "10,000 pF (10 nF), 50 V, X7R", "0402",
          "https://www.digikey.com/en/products/detail/murata-electronics/GRM155R71H103KA88D/1033252",
          value=1e-8, tolerance=.10, value_kind="capacitance", lead_weeks=17),
)})


def normalize_mpn(mpn: str) -> str:
    key = mpn.strip().upper()
    return "FT232BM" if key == "FT232BM-REEL" else key


def lookup(mpn: str) -> Entry:
    key = normalize_mpn(mpn)
    return TABLE.get(key) or Entry(key, "unknown")
