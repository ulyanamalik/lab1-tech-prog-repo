from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

class ResponseDto(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)

class EnchantmentResponse(ResponseDto):
    code: str
    name: str
    bonus_damage: int
    bonus_defense: float
    bonus_price: int

class ItemResponse(ResponseDto):
    code: str
    name: str
    type: Literal["weapon", "armor"]
    description: str
    price: int
    sell_price: int
    damage: int | None = None
    min_damage: int | None = None
    max_damage: int | None = None
    critical_chance: float | None = None
    defense: float | None = None
    enchantments: list[EnchantmentResponse]

class InventoryEntryResponse(ResponseDto):
    inventory_index: int
    item: ItemResponse

class AchievementResponse(ResponseDto):
    code: str
    name: str
    description: str

class HeroResponse(ResponseDto):
    name: str
    hero_class_code: str
    hero_class_name: str
    level: int
    level_damage_bonus: int
    evasion: float
    barrier: int
    health: int
    max_health: int
    experience: int
    experience_to_next_level: int
    gold: int
    weapon: ItemResponse
    armor: ItemResponse
    inventory: list[InventoryEntryResponse]
    achievements: list[AchievementResponse]

class HeroClassResponse(ResponseDto):
    code: str
    name: str
    base_health: int
    evasion: float
    barrier: int
    starter_kit: list[ItemResponse]

class LocationResponse(ResponseDto):
    code: str
    name: str
    recommended_level: int

class TacticResponse(ResponseDto):
    code: str
    name: str
    description: str

class TradeResponse(ResponseDto):
    item: ItemResponse
    gold_change: int
    hero: HeroResponse

class EquipmentChangeResponse(ResponseDto):
    item: ItemResponse
    hero: HeroResponse

class ParticipantResponse(ResponseDto):
    code: str
    name: str
    max_health: int

class BattleEventResponse(ResponseDto):
    round: int
    type: Literal["hit", "critical_hit", "evade", "absorb", "power_strike", "defend", "death"]
    source: Literal["hero", "enemy"]
    target: Literal["hero", "enemy"]
    amount: int
    target_health_after: int

class BattleResponse(ResponseDto):
    hero: ParticipantResponse
    enemy: ParticipantResponse
    outcome: Literal["victory", "defeat"]
    events: list[BattleEventResponse]

class RewardsResponse(ResponseDto):
    experience: int
    gold: int
    loot: list[ItemResponse]
    levels_gained: int

class ExpeditionResponse(ResponseDto):
    seed: str
    location_code: str
    tactic_code: str
    battle: BattleResponse
    rewards: RewardsResponse

class ExpeditionResultResponse(ResponseDto):
    expedition: ExpeditionResponse
    hero: HeroResponse