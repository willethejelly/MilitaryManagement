
from dataclasses import dataclass


@dataclass
class Personnel:

    discord_id: str
    roblox_username: str
    rank: str
    alias: str
    unit: str
    ep: int
    tp: int
    pr: int
    last_event: str
    promotion: bool
    strikes: int
    loa: bool
    region: str
    medical_certification: str
