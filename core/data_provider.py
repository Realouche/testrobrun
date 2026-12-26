class AuthorizedGameDataProvider:
    """
    Adapter boundary for documented/public game data only.

    Implement fetch_entities() if Robrun provides an official API, export,
    telemetry feed, or another explicitly permitted data source.
    """
    name = "Authorized game data"

    def is_available(self):
        return False

    def fetch_entities(self):
        # No undocumented process-memory reading or anti-cheat bypass.
        return []
