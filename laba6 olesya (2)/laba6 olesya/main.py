from decorator import to_int


@to_int
def divide(a: float, b: float) -> int:
    return a / b


@to_int
def circle_area(radius: float) -> int:
    return 3.14159 * (radius ** 2)


if __name__ == "__main__":
    print("10 / 3 ->", divide(10, 3))         
    print("-7 / 2 ->", divide(-7, 2))       
    print("Площа кола (r=2.5) ->", circle_area(2.5))