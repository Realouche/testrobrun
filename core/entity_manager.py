from core.entities import Entity

class EntityManager:
    """Stores the latest entities from enabled, permitted data providers."""
    def __init__(self):
        self._entities = []

    def replace(self, entities):
        self._entities = [
            e for e in entities
            if isinstance(e, Entity)
        ]

    def all(self):
        return list(self._entities)

    def by_category(self, category):
        return [e for e in self._entities if e.category == category]
