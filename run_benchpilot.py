
from benchpilot.core.execution_manager import ExecutionManager


def main():

    manager = ExecutionManager()

    results = manager.run_tests()

    print("\n========== BENCHPILOT EXECUTION SUMMARY ==========")

    for key, value in results.items():
        print(f"{key.upper():<15}: {value}")


if __name__ == "__main__":
    main()
