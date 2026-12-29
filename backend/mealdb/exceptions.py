class MealDBError(Exception):
    """Bazowy błąd klienta TheMealDB."""


class MealDBTimeout(MealDBError):
    def __init__(self, message: str = "Przekroczono czas oczekiwania na TheMealDB"):
        super().__init__(message)


class MealDBHTTPError(MealDBError):
    def __init__(self, status_code: int, message: str | None = None):
        self.status_code = status_code
        msg = message or f"TheMealDB zwróciło HTTP {status_code}"
        super().__init__(msg)


class MealDBParseError(MealDBError):
    def __init__(self, message: str = "Nie udało się odczytać odpowiedzi TheMealDB"):
        super().__init__(message)


class MealDBNotFound(MealDBError):
    def __init__(self, meal_id: str):
        self.meal_id = meal_id
        super().__init__(f"Nie znaleziono przepisu o id {meal_id}")