from dataclasses import dataclass


@dataclass
class App:
    name: str = "Sweet Madjool"

    def run(self) -> None:
        print(f"{self.name} is running")


def create_app() -> App:
    return App()
