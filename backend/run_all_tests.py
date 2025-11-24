#!/usr/bin/env python
"""
KMS Notify - Test Runner Script
Runs all backend tests and generates a summary report
"""

import subprocess
import sys
import time
from datetime import datetime


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def print_section(text):
    """Print a formatted section"""
    print("\n" + "-" * 80)
    print(f"  {text}")
    print("-" * 80 + "\n")


def run_command(cmd, description):
    """Run a command and return the result"""
    print(f"Running: {description}")
    print(f"Command: {cmd}\n")
    
    start_time = time.time()
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True
    )
    elapsed_time = time.time() - start_time
    
    return result, elapsed_time


def main():
    """Main test runner"""
    print_header("KMS NOTIFY - COMPREHENSIVE TEST SUITE")
    print(f"Test Run Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    total_time = 0
    
    # Test 1: Django Unit Tests
    print_section("1. Running Django Unit Tests")
    cmd = "python manage.py test api.tests -v 2"
    result, elapsed = run_command(cmd, "Django Unit Tests")
    total_time += elapsed
    
    if result.returncode == 0:
        print("✅ Django Unit Tests: PASSED")
        # Count tests from output
        if "Ran" in result.stderr:
            import re
            match = re.search(r'Ran (\d+) test', result.stderr)
            if match:
                count = int(match.group(1))
                total_tests += count
                passed_tests += count
                print(f"   Tests Run: {count}")
    else:
        print("❌ Django Unit Tests: FAILED")
        print(result.stderr)
        failed_tests += 1
    
    print(f"   Time: {elapsed:.2f}s")
    
    # Test 2: Integration Tests
    print_section("2. Running Integration Tests")
    cmd = "python test_api_flow.py"
    result, elapsed = run_command(cmd, "API Flow Integration Test")
    total_time += elapsed
    
    if result.returncode == 0 and "ALL TESTS PASSED" in result.stdout:
        print("✅ Integration Tests: PASSED")
        print("   Scenarios: 5")
        total_tests += 5
        passed_tests += 5
    else:
        print("❌ Integration Tests: FAILED")
        print(result.stdout)
        print(result.stderr)
        failed_tests += 1
    
    print(f"   Time: {elapsed:.2f}s")
    
    # Summary
    print_header("TEST SUMMARY")
    print(f"Total Tests Run:     {total_tests}")
    print(f"Tests Passed:        {passed_tests} ✅")
    print(f"Tests Failed:        {failed_tests} ❌")
    print(f"Success Rate:        {(passed_tests/total_tests*100) if total_tests > 0 else 0:.1f}%")
    print(f"Total Execution Time: {total_time:.2f}s")
    print(f"\nTest Run Completed:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if failed_tests == 0:
        print("\n🎉 ALL TESTS PASSED! 🎉\n")
        return 0
    else:
        print(f"\n⚠️  {failed_tests} TEST(S) FAILED ⚠️\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
