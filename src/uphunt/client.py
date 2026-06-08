from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

try:
    from typing import Literal
except ImportError:  # pragma: no cover - Python <3.8 fallback
    from typing_extensions import Literal  # type: ignore

import httpx

from .errors import UpHuntError

Timeline = Literal[
    "Less than 1 month",
    "1 to 3 months",
    "3 to 6 months",
    "More than 6 months",
]
ReasoningEffort = Literal["low", "medium", "high"]

DEFAULT_BASE_URL = "https://uphunt.io"


class UpHunt:
    """Synchronous client for the UpHunt API.

    Args:
        api_key: Your UpHunt API key. Falls back to the ``UPHUNT_API_KEY``
            environment variable.
        base_url: API base URL. Defaults to ``https://uphunt.io``.
        timeout: Request timeout in seconds.

    Usage::

        from uphunt import UpHunt

        with UpHunt() as client:
            client.apply(job_id="~01abc", cover_letter="Hi…")
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        key = api_key or os.environ.get("UPHUNT_API_KEY")
        if not key:
            raise ValueError(
                "UpHunt: missing API key. Pass api_key=... or set UPHUNT_API_KEY."
            )
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={"x-api-key": key},
            timeout=timeout,
        )

    def __enter__(self) -> "UpHunt":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
    ) -> Any:
        if params:
            params = {k: v for k, v in params.items() if v is not None}
        resp = self._client.request(method, path, params=params, json=json)

        body: Any
        try:
            body = resp.json() if resp.content else None
        except ValueError:
            body = resp.text

        if not resp.is_success:
            if isinstance(body, dict) and "error" in body:
                message = str(body["error"])
            else:
                message = body if isinstance(body, str) and body else resp.reason_phrase
            raise UpHuntError(message, status_code=resp.status_code, body=body)

        return body

    # ── Applications ──────────────────────────────────────────────────────

    def apply(
        self,
        *,
        job_id: str,
        cover_letter: str,
        profile_id: Optional[str] = None,
        proposal: Optional[Dict[str, Any]] = None,
        auto_fill_other_questions: Optional[bool] = None,
        question_answers: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Queue a proposal submission. One credit is deducted on success."""
        payload: Dict[str, Any] = {"jobId": job_id, "coverLetter": cover_letter}
        if profile_id is not None:
            payload["profileId"] = profile_id
        if proposal is not None:
            payload["proposal"] = proposal
        if auto_fill_other_questions is not None:
            payload["autoFillOtherQuestions"] = auto_fill_other_questions
        if question_answers is not None:
            payload["questionAnswers"] = question_answers
        return self._request("POST", "/api/auto-apply-v2/apply", json=payload)

    def status(
        self,
        *,
        queue_id: Optional[str] = None,
        job_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Poll an application's status by ``queue_id`` or ``job_id``."""
        return self._request(
            "GET",
            "/api/auto-apply-v2/status",
            params={"queueId": queue_id, "jobId": job_id},
        )

    def applied_jobs(
        self,
        *,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Paginated list of jobs you've applied to."""
        return self._request(
            "GET",
            "/api/auto-apply-v2/applied-jobs",
            params={"limit": limit, "offset": offset, "status": status},
        )

    # ── Proposals ─────────────────────────────────────────────────────────

    def generate_proposal(
        self,
        *,
        job_id: Optional[str] = None,
        job_title: Optional[str] = None,
        job_description: Optional[str] = None,
        feed_id: Optional[str] = None,
        reasoning_effort: Optional[ReasoningEffort] = None,
    ) -> Dict[str, Any]:
        """Generate an AI cover letter for a job."""
        payload: Dict[str, Any] = {}
        if job_id is not None:
            payload["jobId"] = job_id
        if job_title is not None:
            payload["jobTitle"] = job_title
        if job_description is not None:
            payload["jobDescription"] = job_description
        if feed_id is not None:
            payload["feedId"] = feed_id
        if reasoning_effort is not None:
            payload["reasoningEffort"] = reasoning_effort
        return self._request("POST", "/api/auto-apply-v2/generate-proposal", json=payload)

    # ── Freelancers ───────────────────────────────────────────────────────

    def freelancers(self) -> Dict[str, Any]:
        """List the freelancers in your agency and their profiles."""
        return self._request("GET", "/api/auto-apply-v2/freelancers")

    # ── Data reads ────────────────────────────────────────────────────────

    def get_job(self, ciphertext: str) -> Dict[str, Any]:
        """Fetch a single archived Upwork job by its ciphertext (``~02…``)."""
        return self._request(
            "GET", "/api/jobs/by-ciphertext", params={"cipher": ciphertext}
        )

    def get_client_jobs(self, company_id: str) -> Dict[str, Any]:
        """Fetch a buyer's open jobs and work history by Upwork companyId."""
        return self._request("GET", f"/api/clients/{company_id}/jobs")
