"""Official UpHunt SDK for Python.

Docs: https://uphunt.io/docs

    from uphunt import UpHunt

    client = UpHunt()  # reads UPHUNT_API_KEY
    result = client.apply(job_id="~01abc", cover_letter="Hi…")
    print(result["queueId"])
"""

from .client import UpHunt
from .errors import UpHuntError

__all__ = ["UpHunt", "UpHuntError"]
__version__ = "0.1.0"
