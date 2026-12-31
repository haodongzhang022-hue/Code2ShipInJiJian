import unittest

from video_generation.middleware import CreateVideoRequest, JobNotFoundError, JobStatus, VideoGenerationService


class SuccessfulProvider:
    def generate(self, request: CreateVideoRequest) -> str:
        return f"https://cdn.example.com/{request.prompt}.mp4"


class FailingProvider:
    def generate(self, request: CreateVideoRequest) -> str:
        raise RuntimeError("provider unavailable")


class VideoGenerationServiceTests(unittest.TestCase):
    def test_submit_success_job(self) -> None:
        service = VideoGenerationService(provider=SuccessfulProvider())

        job_id = service.submit(CreateVideoRequest(prompt="city-night", duration_seconds=10))
        job = service.get_job(job_id)

        self.assertEqual(job.status, JobStatus.SUCCEEDED)
        self.assertEqual(job.output_url, "https://cdn.example.com/city-night.mp4")
        self.assertIsNone(job.error)

    def test_submit_failed_job(self) -> None:
        service = VideoGenerationService(provider=FailingProvider())

        job_id = service.submit(CreateVideoRequest(prompt="city-night", duration_seconds=10))
        job = service.get_job(job_id)

        self.assertEqual(job.status, JobStatus.FAILED)
        self.assertEqual(job.error, "provider unavailable")

    def test_invalid_request_rejected(self) -> None:
        service = VideoGenerationService(provider=SuccessfulProvider())

        with self.assertRaises(ValueError):
            service.submit(CreateVideoRequest(prompt=" ", duration_seconds=1))

        with self.assertRaises(ValueError):
            service.submit(CreateVideoRequest(prompt="ok", duration_seconds=0))

    def test_unknown_job_raises(self) -> None:
        service = VideoGenerationService(provider=SuccessfulProvider())

        with self.assertRaises(JobNotFoundError):
            service.get_job("missing")


if __name__ == "__main__":
    unittest.main()
