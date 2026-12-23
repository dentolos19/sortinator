import random

ORDERS = ("Random", "Nearly sorted", "Reversed", "Sorted", "Few different")
SIZES = (10, 25, 50, 100, 200)


def generate_list(
    length: int,
    minimum_value: int = 0,
    maximum_value: int = 100,
    order: str = ORDERS[0],
) -> list[int]:
    values = [random.randint(minimum_value, maximum_value) for _ in range(length)]

    match order:
        case "Few different":
            choices = random.sample(values, min(4, length))
            values = [random.choice(choices) for _ in values]
        case "Nearly sorted":
            values.sort()
            for _ in range(length // 10):
                first, second = random.sample(range(length), 2)
                values[first], values[second] = values[second], values[first]
        case "Reversed":
            values.sort(reverse=True)
        case "Sorted":
            values.sort()

    return values
