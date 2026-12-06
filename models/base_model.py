from abc import ABC, abstractmethod
from typing import List, Dict
from utils.exceptions import InvalidParameterError


class EpidemicModel(ABC):
    """Klasa abstrakcyjna reprezentująca ogólny model epidemiczny."""

    def __init__(self, population: int, initial_infected: int, beta: float, gamma: float, days: int):
        # Hermetyzacja: walidacja przez settery i przechowywanie w atrybutach chronionych
        self.population = population
        self.initial_infected = initial_infected
        self.beta = beta
        self.gamma = gamma
        self.days = days

    @property
    def population(self) -> int:
        return self._population

    @population.setter
    def population(self, value: int):
        if value <= 0:
            raise InvalidParameterError("Populacja musi być większa od 0.")
        self._population = value

    @property
    def initial_infected(self) -> int:
        return self._initial_infected

    @initial_infected.setter
    def initial_infected(self, value: int):
        if value < 0 or value > self._population:
            raise InvalidParameterError("Liczba początkowo zakażonych musi być w przedziale [0, populacja].")
        self._initial_infected = value

    @property
    def beta(self) -> float:
        return self._beta

    @beta.setter
    def beta(self, value: float):
        if not (0.0 <= value <= 1.0):
            raise InvalidParameterError("Współczynnik transmisji (beta) musi być z przedziału [0, 1].")
        self._beta = value

    @property
    def gamma(self) -> float:
        return self._gamma

    @gamma.setter
    def gamma(self, value: float):
        if not (0.0 <= value <= 1.0):
            raise InvalidParameterError("Współczynnik wyzdrowień (gamma) musi być z przedziału [0, 1].")
        self._gamma = value

    @property
    def days(self) -> int:
        return self._days

    @days.setter
    def days(self, value: int):
        if value <= 0:
            raise InvalidParameterError("Liczba dni symulacji musi być większa od 0.")
        self._days = value

    @abstractmethod
    def run(self) -> List[Dict[str, float]]:
        """Uruchamia symulację i zwraca listę słowników z wynikami dla każdego dnia."""
        pass