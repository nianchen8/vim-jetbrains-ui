from dataclasses import dataclass
from typing import Final, TypeVar


T = TypeVar("T")
DEFAULT_LIMIT: Final = 10


@dataclass(frozen=True)
class User:
    name: str
    age: int = 0

    def greeting(self, prefix: str) -> str:
        return f"{prefix} {self.name}"


def repeat(value: T, times: int = DEFAULT_LIMIT) -> list[T]:
    return [value] * times


def main() -> None:
    user = User("Ada")
    messages = repeat(user.greeting("Hello"), 2)
    print(messages)


if __name__ == "__main__":
    main()
