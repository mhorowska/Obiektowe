# Symulator Modelu Epidemicznego

Aplikacja desktopowa w języku Python służąca do symulacji rozprzestrzeniania się epidemii za pomocą modeli przedziałowych **SIR** oraz **SIS**. Projekt realizowany w ramach kursu Programowanie Obiektowe (Politechnika Poznańska).

## Funkcjonalności

- **Symulacja modeli epidemicznych:**
  - **SIR** (Susceptible – Infected – Recovered) – model z nabywaniem trwałej odporności.
  - **SIS** (Susceptible – Infected – Susceptible) – model bez trwałej odporności.
- **Konfiguracja parametrów w GUI:** możliwość zmiany wielkości populacji ($N$), liczby początkowo zakażonych ($I_0$), współczynnika transmisji ($\beta$), współczynnika wyzdrowień ($\gamma$) oraz liczby dni.
- **Wizualizacja wyników:** generowanie wykresów przebiegu epidemii oraz porównywanie krzywych zakażeń między modelami przy użyciu biblioteki `matplotlib`.
- **Eksport danych:** zapis wyników symulacji do plików w formacie **CSV** lub **JSON**.
- **Wielowątkowość:** uruchamianie obliczeń w tle (`threading`) oraz równoległe porównywanie wszystkich dostępnych modeli (`ThreadPoolExecutor`) bez blokowania interfejsu graficznego.
- **Obsługa błędów i logowanie:** walidacja danych wejściowych z wykorzystaniem własnego wyjątku `InvalidParameterError` oraz zapis zdarzeń i błędów do pliku `app.log`.

## Architektura i paradygmaty OOP

Projekt został podzielony na pakiety zgodnie z zasadami programowania obiektowego oraz praktykami SOLID:

- **Hermetyzacja:** walidacja i ochrona parametrów symulacji za pomocą właściwości `@property` w klasie `EpidemicModel`.
- **Abstrakcja i dziedziczenie:** klasa abstrakcyjna `EpidemicModel(ABC)` oraz dziedziczące po niej klasy `SIRModel` i `SISModel`.
- **Interfejsy i wzorzec Strategii:** interfejs `ResultExporter(ABC)` z dwiema niezależnymi implementacjami (`CSVExporter`, `JSONExporter`).
- **Polimorfizm i zasada Open/Closed:** dodanie nowego modelu (np. SEIR) lub formatu eksportu wymaga jedynie utworzenia nowej klasy i dopisania jej do rejestru w `gui/app_window.py`, bez modyfikacji głównej logiki aplikacji.

## Struktura projektu

```text
epidemic_simulator/
├── main.py                  # Punkt wejścia aplikacji
├── requirements.txt         # Zależności projektu
├── models/                  # Modele epidemiczne
│   ├── base_model.py        # Klasa abstrakcyjna EpidemicModel
│   ├── sir_model.py         # Implementacja modelu SIR
│   └── sis_model.py         # Implementacja modelu SIS
├── storage/                 # Warstwa trwałości danych
│   ├── exporter.py          # Interfejs ResultExporter
│   ├── csv_exporter.py      # Eksport do CSV
│   └── json_exporter.py     # Eksport do JSON
├── utils/                   # Narzędzia pomocnicze
│   ├── exceptions.py        # Własny wyjątek InvalidParameterError
│   └── logger.py            # Konfiguracja logowania do pliku app.log
└── gui/                     # Interfejs graficzny
    └── app_window.py        # Okno aplikacji (Tkinter) i obsługa wątków
