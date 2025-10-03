from app.services.data_repository import repository
repository.load()
print('count', len(repository.events))
print('first', repository.events[:1])
