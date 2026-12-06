from typing import List, Dict
from models.base_model import EpidemicModel


class SIRModel(EpidemicModel):
    """Model SIR (Susceptible - Infected - Recovered)."""

    def run(self) -> List[Dict[str, float]]:
        s = float(self.population - self.initial_infected)
        i = float(self.initial_infected)
        r = 0.0
        n = float(self.population)

        results = []
        for day in range(self.days + 1):
            results.append({
                "day": day,
                "S": round(s, 2),
                "I": round(i, 2),
                "R": round(r, 2)
            })
            new_infected = (self.beta * s * i) / n
            new_recovered = self.gamma * i

            s -= new_infected
            i += new_infected - new_recovered
            r += new_recovered

        return results