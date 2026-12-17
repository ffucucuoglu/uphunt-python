# uphunt: Upwork API SDK for Python

[![PyPI](https://img.shields.io/pypi/v/uphunt)](https://pypi.org/project/uphunt/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/ffucucuoglu/uphunt-python/blob/main/LICENSE)

Official **UpHunt** SDK for Python: auto-apply to Upwork jobs, fetch archived job & client data, and generate AI proposals, all from your own stack.

- 📚 Full API docs: **https://uphunt.io/docs**
- 🔑 Get an API key: [**UpHunt dashboard**](https://uphunt.io/dashboard), Settings, API

## Install

```bash
pip install uphunt
```

Requires Python 3.9+.

## Quickstart

```python
from uphunt import UpHunt

client = UpHunt(api_key="...")  # or set UPHUNT_API_KEY in the environment

# Apply to a job
result = client.apply(
    job_id="~022053140178050136031",
    cover_letter="Hi, I'd love to help with this project…",
    proposal={"hourlyRate": 65, "timeline": "1 to 3 months"},
)
print(result["queueId"])

# Poll status
status = client.status(queue_id=result["queueId"])
print(status["applicationStatus"])  # 'processing' | 'applied' | …
```

Use it as a context manager to close the connection pool automatically:

```python
with UpHunt() as client:
    jobs = client.applied_jobs(limit=10, status="applied")
```

## Methods

| Method | REST endpoint |
|---|---|
| `apply(...)` | `POST /api/auto-apply-v2/apply` |
| `status(queue_id=, job_id=)` | `GET /api/auto-apply-v2/status` |
| `applied_jobs(limit=, offset=, status=)` | `GET /api/auto-apply-v2/applied-jobs` |
| `generate_proposal(...)` | `POST /api/auto-apply-v2/generate-proposal` |
| `freelancers()` | `GET /api/auto-apply-v2/freelancers` |
| `get_job(ciphertext)` | `GET /api/jobs/by-ciphertext` |
| `get_client_jobs(company_id)` | `GET /api/clients/:companyId/jobs` |

## Error handling

Any non-2xx response raises `UpHuntError` with `.status_code` and `.body`:

```python
from uphunt import UpHunt, UpHuntError

try:
    client.apply(job_id="~01abc", cover_letter="…")
except UpHuntError as err:
    print(err.status_code, err, err.body)
```

## Generate a proposal, then apply

```python
gen = client.generate_proposal(job_id="~01abc", reasoning_effort="medium")
client.apply(job_id="~01abc", cover_letter=gen["proposal"])
```

## Related

- [uphunt-mcp](https://github.com/ffucucuoglu/uphunt-mcp): the same data inside Claude, Cursor and any MCP client
- [uphunt for Node.js](https://github.com/ffucucuoglu/uphunt-node)
- [Upwork jobs dataset](https://github.com/ffucucuoglu/upwork-jobs-dataset): free sample and market statistics
- [uphunt.io](https://uphunt.io): AI-scored Upwork job alerts and proposals

Not affiliated with, endorsed by or sponsored by Upwork.

## License

MIT © UpHunt
