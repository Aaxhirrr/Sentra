from app.utils.time import parse_datetime
from pandas import Timestamp

print(parse_datetime('2024-06-15 10:15:05'))
print(parse_datetime('2024-06-15T10:15:05Z'))
print(parse_datetime(str(Timestamp('2024-06-15 10:15:05'))))
