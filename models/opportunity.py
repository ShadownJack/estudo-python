from dataclasses import dataclass


@dataclass
class OpportunityData:
    """Equivalente a um Java Record / POJO de massa de teste."""

    name: str
    amount: int = 10000
    stage: str = "Prospecting"
