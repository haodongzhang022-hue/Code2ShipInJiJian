# Code2ShipInJiJian
A tool to create videos with code.

## Video generation middle layer

This repository now includes a minimal "infrastructure + middle layer" implementation:

- Unified request contract (`CreateVideoRequest`)
- Unified job state model (`JobStatus`, `JobRecord`)
- Provider abstraction (`VideoProvider`)
- Service orchestration (`VideoGenerationService`) for submit/query flow

Core code:
- `/home/runner/work/Code2ShipInJiJian/Code2ShipInJiJian/video_generation/middleware.py`

Run tests:

```bash
cd /home/runner/work/Code2ShipInJiJian/Code2ShipInJiJian
python -m unittest discover -s tests -p 'test_*.py'
```
