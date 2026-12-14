"""Small isolated local latency probe; not a production load or usability test.

Run: python scripts/benchmark_core.py --samples 30 --output docs/evidence/local_latency.json
Creates a temporary SQLite database and never opens the application's normal database.
"""
import argparse
import json
import math
import os
import platform
import re
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models.course import Course
from app.models.quiz import Quiz
from app.models.user import User
from config import TestConfig


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', type=int, default=30)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.samples < 1:
        parser.error('--samples must be positive')
    with tempfile.TemporaryDirectory(prefix='quiz-latency-') as directory:
        root = Path(directory)
        class BenchConfig(TestConfig):
            SQLALCHEMY_DATABASE_URI = f'sqlite:///{root / "bench.sqlite"}'
            UPLOAD_FOLDER = str(root / 'uploads')
            WTF_CSRF_ENABLED = True

        app = create_app(BenchConfig)
        with app.app_context():
            user = User(name='Benchmark', email='benchmark@example.test', role='STUDENT',
                        password_hash=generate_password_hash('benchmark-only-password'))
            course = Course(title='Benchmark course', description='Temporary', status='ACTIVE')
            db.session.add_all([user, course])
            db.session.commit()
            db.session.add(Quiz(course_id=course.course_id, title='Benchmark quiz', time_limit_min=10,
                                attempt_limit=1, result_visibility='AFTER_SUBMISSION',
                                auto_submit=True, status='PUBLISHED'))
            db.session.commit()
        timings = {'login_post': [], 'courses_get': [], 'quizzes_get': []}
        failures = []
        for _ in range(args.samples):
            client = app.test_client()
            page = client.get('/auth/login')
            match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', page.data)
            if not match:
                raise RuntimeError('CSRF token not found')
            requests = [
                ('login_post', lambda: client.post('/auth/login', data={'csrf_token': match.group(1).decode(),
                  'email': 'benchmark@example.test', 'password': 'benchmark-only-password'}), 302),
                ('courses_get', lambda: client.get('/student/courses'), 200),
                ('quizzes_get', lambda: client.get('/quizzes/'), 200),
            ]
            for name, request, expected in requests:
                start = time.perf_counter()
                response = request()
                timings[name].append((time.perf_counter() - start) * 1000)
                if response.status_code != expected:
                    failures.append({'operation': name, 'status': response.status_code, 'expected': expected})
        summary = {}
        for name, values in timings.items():
            values.sort()
            summary[name] = {'samples': len(values), 'median_ms': round(statistics.median(values), 3),
                             'p95_ms': round(values[math.ceil(.95 * len(values)) - 1], 3),
                             'max_ms': round(max(values), 3)}
        result = {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                  'method': 'Sequential Flask test_client requests with CSRF and temporary file SQLite; no network',
                  'concurrency': 1, 'data': 'One student, one course and one quiz; synthetic only',
                  'environment': {'python': platform.python_version(), 'platform': platform.platform(),
                                  'cpu': platform.processor() or 'not reported', 'logical_cpus': os.cpu_count(),
                                  'flask': version('Flask'), 'sqlalchemy': version('SQLAlchemy')},
                  'results': summary, 'unexpected_http_responses': failures,
                  'limitation': 'Not a representative load or production deployment; not SRS performance acceptance.'}
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(result, indent=2))
        if failures:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
