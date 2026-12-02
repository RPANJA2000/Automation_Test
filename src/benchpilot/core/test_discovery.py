
from pathlib import Path
import pytest


class TestDiscovery:

    def __init__(self, tests_root=None):

        project_root = Path(__file__).resolve().parents[3]

        self.tests_root = (
            Path(tests_root)
            if tests_root
            else project_root / "tests"
        )

    def discover_modules(self):

        modules = []

        for directory in self.tests_root.iterdir():

            if not directory.is_dir():
                continue

            if directory.name.startswith("__"):
                continue

            if directory.name == "CommonUtil":
                continue

            test_directory = directory / "Automated_tests"

            if test_directory.is_dir():
                modules.append(directory.name)

        return sorted(modules)

    def get_module_test_path(self, module_name):

        if module_name not in self.discover_modules():
            raise ValueError(f"Unknown test module: {module_name}")

        return self.tests_root / module_name / "Automated_tests"

    def discover_test_files(self, module_name=None):

        if module_name:
            test_directory = self.get_module_test_path(module_name)
            return sorted(test_directory.glob("test_*.py"))

        test_files = []

        for module in self.discover_modules():
            test_files.extend(self.discover_test_files(module))

        return test_files

    def discover_test_cases(self, module_name=None):

        test_paths = self.discover_test_files(module_name)
        collected_tests = []

        class TestCollector:

            def pytest_collection_finish(self, session):

                for item in session.items:
                    collected_tests.append({
                        "name": item.name,
                        "node_id": item.nodeid,
                        "file": str(item.path)
                    })

        collector = TestCollector()

        pytest_args = [str(path) for path in test_paths]
        pytest_args.extend(["--collect-only", "-q"])

        pytest.main(
            pytest_args,
            plugins=[collector]
        )

        return collected_tests
