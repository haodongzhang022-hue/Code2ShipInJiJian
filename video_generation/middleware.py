from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional, Protocol
from uuid import uuid4


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass(frozen=True)
class CreateVideoRequest:
    prompt: str
    duration_seconds: int
    resolution: str = "1920x1080"


@dataclass
class JobRecord:
    id: str
    status: JobStatus
    request: CreateVideoRequest
    output_url: Optional[str] = None
    error: Optional[str] = None


class JobNotFoundError(KeyError):
    pass


class VideoProvider(Protocol):
    def generate(self, request: CreateVideoRequest) -> str:
        """Generate a video and return the output URL/path."""


class VideoGenerationService:
    """A minimal middle layer that hides provider details behind a job interface."""

    def __init__(self, provider: VideoProvider) -> None:
        self._provider = provider
        self._jobs: Dict[str, JobRecord] = {}

    def submit(self, request: CreateVideoRequest) -> str:
        if request.duration_seconds <= 0:
            raise ValueError("duration_seconds must be greater than 0")
        if not request.prompt.strip():
            raise ValueError("prompt must not be empty")

        job_id = str(uuid4())
        self._jobs[job_id] = JobRecord(id=job_id, status=JobStatus.PENDING, request=request)
        self._run(job_id)
        return job_id

    def get_job(self, job_id: str) -> JobRecord:
        try:
            return self._jobs[job_id]
        except KeyError as exc:
            raise JobNotFoundError(job_id) from exc

    def _run(self, job_id: str) -> None:
        job = self._jobs[job_id]
        job.status = JobStatus.RUNNING

        try:
            output_url = self._provider.generate(job.request)
        except Exception as exc:  # provider errors are surfaced via failed job state
            job.status = JobStatus.FAILED
            job.error = str(exc)
            return

        job.status = JobStatus.SUCCEEDED
        job.output_url = output_url
