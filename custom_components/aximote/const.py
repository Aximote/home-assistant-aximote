"""Constants for the Aximote integration."""

DOMAIN = "aximote"

CONF_TOKEN = "token"

# DEFAULT_BASE_URL = "http://host.docker.internal:8080"
DEFAULT_BASE_URL = "https://api.aximote.com"

SCAN_INTERVAL_SEC = 180
AUX_POLL_INTERVAL_SEC = 300

# Poll faster while a car charges or drives. The API allows 5 state reads a minute per token,
# so the fast interval is used only for accounts with at most this many cars.
FAST_SCAN_INTERVAL_SEC = 60
FAST_SCAN_MAX_VEHICLES = 4

# Entities that only make sense with a liquid-fuel tank or with a traction battery.
FUEL_ONLY_KEYS = frozenset(
    {
        "fuel_level_pct",
        "fuel_capacity_l",
        "last_trip_fuel_l",
        "last_refuel_amount_l",
    },
)
ELECTRIC_ONLY_KEYS = frozenset(
    {
        "battery_level_pct",
        "battery_capacity_kwh",
        "charging",
        "charging_power_kw",
        "charge_time_remaining_min",
        "last_trip_energy_kwh",
        "last_refuel_energy_kwh",
        "last_refuel_avg_kw",
    },
)
