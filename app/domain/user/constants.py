import re
from typing import Final




# Базовая проверка формата обычного email.
EMAIL_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"[^@\s]+@[^@\s]+\.[^@\s]+"
)