import random

locations = [
    "Школа",
    "Лікарня",
    "Аеропорт",
    "Ресторан",
    "Банк",
    "Кінотеатр",
    "Поліцейська дільниця",
    "Пляж",
    "Готель",
    "Університет",
    "Супермаркет",
    "Космічна станція",
    "Цирк",
    "Музей",
    "Вокзал",
    "Бібліотека",
    "Зоопарк",
    "Підводний човен",
    "Ферма",
    "Театр"
]


def get_random_location():
    return random.choice(locations)


def choose_spy(players):
    return random.choice(list(players.keys()))
