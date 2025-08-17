import random
from datetime import datetime, timedelta, timezone

def generate_otp(length: int = 6) -> str:
    return "".join(str(random.randint(0,9)) for _ in range(length))

def expiry(minustes: int = 10):
    return datetime.now(timezone.utc) + timedelta(minutes=minustes)




