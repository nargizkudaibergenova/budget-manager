from dataclasses import dataclass


@dataclass
class Transaction:
    id: str
    date: str
    kind: str
    category: str
    amount: float
    currency: str