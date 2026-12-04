from lab3.game_systems import GameFacade
from lab3.characters import Hero
from lab3.items import Item
from .mapper import ApiMapper
from .requests import CreateHeroRequest, ExpeditionRequest, InventoryRequest, PurchaseRequest

class InventoryIndexError(ValueError):
    def __init__(self):
        super().__init__("Нет предмета с таким индексом")

class GameApiService:
    def __init__(self, game: GameFacade):
        self.game = game
        self.mapper = ApiMapper(game)

    def heroes(self): return [self.mapper.to_hero_response(h) for h in self.game.heroes]
    def hero(self, name: str): return self.mapper.to_hero_response(self.game.get_hero(name))
    def create_hero(self, request: CreateHeroRequest):
        hero = self.game.create_hero(request.name, request.hero_class_code)
        return self.mapper.to_hero_response(hero)
    def hero_classes(self): return [self.mapper.to_hero_class_response(c) for c in self.game.hero_classes]
    def locations(self): return [self.mapper.to_location_response(loc) for loc in self.game.locations]
    def tactics(self): return [self.mapper.to_tactic_response(t) for t in self.game.tactics]
    def shop(self): return [self.mapper.to_item_response(item) for item in self.game.showcase]

    def buy(self, name: str, request: PurchaseRequest):
        item = self.game.buy(name, request.item_code)
        return self.mapper.to_trade_response(item, -item.price, self.hero(name))

    def sell(self, name: str, request: InventoryRequest):
        hero = self.game.get_hero(name)
        item = self._check_inventory(hero, request)
        price = self.game.sell(name, request.inventory_index)
        return self.mapper.to_trade_response(item, price, self.mapper.to_hero_response(hero))

    def equip(self, name: str, request: InventoryRequest):
        hero = self.game.get_hero(name)
        self._check_inventory(hero, request)
        item = self.game.equip(name, request.inventory_index)
        return self.mapper.to_equipment_response(item, self.mapper.to_hero_response(hero))

    def explore(self, name: str, request: ExpeditionRequest):
        report = self.game.explore(name, request.location_code, request.tactic_code)
        return self.mapper.to_expedition_result_response(report, self.hero(name))

    def journal(self, name: str):
        self.game.get_hero(name)
        return [self.mapper.to_expedition_response(r) for r in self.game.get_journal(name)]

    def _check_inventory(self, hero: Hero, request: InventoryRequest) -> Item:
        if not 0 <= request.inventory_index < len(hero.inventory):
            raise InventoryIndexError()
        return hero.inventory[request.inventory_index]