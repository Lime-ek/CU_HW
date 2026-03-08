import os
import sys
import unittest
from io import StringIO
from pathlib import Path

from tests import test_radius, test_recommend_people


def run_suite(label, module):
    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    buffer = StringIO()
    runner = unittest.TextTestRunner(stream=buffer, verbosity=2)
    result = runner.run(suite)
    failed = len(result.failures) + len(result.errors)
    passed = result.testsRun - failed
    return {
        "label": label,
        "tests_run": result.testsRun,
        "passed": passed,
        "failed": failed,
        "successful": result.wasSuccessful(),
        "output": buffer.getvalue(),
    }


def write_github_summary(results, completed_tasks):
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_file:
        return

    lines = [
        "# Проверка домашнего задания",
        "",
        "| Задание | Пройдено тестов |",
        "| --- | --- |",
    ]
    for result in results:
        lines.append(f"| {result['label']} | {result['passed']}/{result['tests_run']} |")
    lines.append("")
    lines.append(f"Полностью выполнено заданий: **{completed_tasks}/{len(results)}**")
    Path(summary_file).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    suites = [
        ("Задание 1: people_in_network_radius", test_radius),
        ("Задание 2: recommend_people", test_recommend_people),
    ]

    results = [run_suite(label, module) for label, module in suites]
    completed_tasks = sum(1 for result in results if result["successful"])

    print("Проверка решений")
    print()
    for result in results:
        print(f"{result['label']}: {result['passed']}/{result['tests_run']} тестов")
        if not result["successful"]:
            print(result["output"])

    print(f"Полностью выполнено заданий: {completed_tasks}/{len(results)}")
    write_github_summary(results, completed_tasks)

    return 0 if completed_tasks == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
