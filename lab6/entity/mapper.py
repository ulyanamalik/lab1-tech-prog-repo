
from lab3.characters import Hero, HeroClass, Achievement
from lab3.items import (
    Item,
    ItemCatalog,
    Weapon,
    Armor,
    get_enchantment_by_code,
)

from .model import (
    AchievementEntity,
    EnchantmentEntity,
    HeroEntity,
    HeroItemEntity,
)


def to_item_entity(item: Item, slot: str) -> HeroItemEntity:
    return HeroItemEntity(
        item_code=item.code,
        slot=slot,
        enchantments=[
            EnchantmentEntity(enchantment_index=i, code=e.code)
            for i, e in enumerate(item.enchantments)
        ],
    )


def to_entity(hero: Hero, entity: HeroEntity) -> HeroEntity:
    entity.name = hero.name
    entity.class_code = hero.hero_class.code
    entity.hero_level = hero.level
    entity.experience = hero.experience
    entity.gold = hero.gold

    entity.items = [
        to_item_entity(hero.weapon, "WEAPON"),
        to_item_entity(hero.armor, "ARMOR"),
        *(to_item_entity(item, "BACKPACK") for item in hero.inventory),
    ]

    existing = {a.code: a for a in entity.achievements}
    entity.achievements = {
        existing.get(a.code) or AchievementEntity(code=a.code)
        for a in hero.achievements
    }

    return entity


def to_hero(entity: HeroEntity, catalog: ItemCatalog) -> Hero:
    builder = (
        Hero.Builder()
        .set_name(entity.name)
        .set_hero_class(HeroClass.by_code(entity.class_code))
        .set_level(entity.hero_level)
        .set_experience(entity.experience)
        .set_gold(entity.gold)
        .set_achievements([
            Achievement.by_code(a.code)
            for a in entity.achievements
        ])
    )

    inventory: list[Item] = []

    for saved in entity.items:
        item = catalog.create(saved.item_code)

        for enchantment in saved.enchantments:
            item.enchant(get_enchantment_by_code(enchantment.code))

        if saved.slot == "WEAPON" and isinstance(item, Weapon):
            builder.set_weapon(item)

        elif saved.slot == "ARMOR" and isinstance(item, Armor):
            builder.set_armor(item)

        elif saved.slot == "BACKPACK":
            inventory.append(item)

        else:
            raise ValueError(
                f"Предмет {saved.item_code} не подходит для слота {saved.slot}"
            )

    return builder.set_inventory(inventory).build()
