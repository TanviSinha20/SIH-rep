"""
Test runner script for Smart Tourist Safety System
"""

import subprocess
import sys
import os
from pathlib import Path

def run_tests():
    """Run all tests with coverage"""
    print("🧪 Running Smart Tourist Safety System Tests")
    print("=" * 50)
    
    # Check if pytest is installed
    try:
        import pytest
    except ImportError:
        print("❌ pytest not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest", "pytest-asyncio", "pytest-cov"])
    
    # Test configuration
    test_args = [
        sys.executable,
        "-m",
        "pytest",
        "tests/",
        "-v",  # Verbose output
        "--tb=short",  # Short traceback format
        "--cov=.",  # Coverage for all modules
        "--cov-report=html",  # HTML coverage report
        "--cov-report=term-missing",  # Terminal coverage report
    ]
    
    # Add asyncio mode for async tests
    test_args.extend(["-p", "no:warnings"])
    
    print("📋 Test Configuration:")
    print(f"   - Test Directory: tests/")
    print(f"   - Coverage Report: HTML + Terminal")
    print(f"   - Verbose Output: Enabled")
    print()
    
    # Run tests
    try:
        result = subprocess.run(test_args, check=True)
        print("\n✅ All tests passed!")
        print(f"📊 Coverage report generated in htmlcov/index.html")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print("❌ pytest not found. Please install pytest:")
        print("   pip install pytest pytest-asyncio pytest-cov")
        return False

def run_specific_test(test_file):
    """Run a specific test file"""
    print(f"🧪 Running specific test: {test_file}")
    print("=" * 50)
    
    test_args = [
        sys.executable,
        "-m",
        "pytest",
        f"tests/{test_file}",
        "-v",
        "--tb=short"
    ]
    
    try:
        result = subprocess.run(test_args, check=True)
        print(f"\n✅ Test {test_file} passed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Test {test_file} failed with exit code {e.returncode}")
        return False

def run_api_tests():
    """Run API endpoint tests"""
    print("🌐 Running API Endpoint Tests")
    print("=" * 50)
    
    api_tests = [
        "test_auth.py",
        "test_sos.py", 
        "test_geofencing.py"
    ]
    
    all_passed = True
    for test_file in api_tests:
        if os.path.exists(f"tests/{test_file}"):
            print(f"\n📝 Running {test_file}...")
            if not run_specific_test(test_file):
                all_passed = False
        else:
            print(f"⚠️  Test file {test_file} not found")
    
    if all_passed:
        print("\n✅ All API tests passed!")
    else:
        print("\n❌ Some API tests failed!")
    
    return all_passed

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking Dependencies")
    print("=" * 50)
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pytest",
        "pytest-asyncio",
        "pytest-cov"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Install them with: pip install " + " ".join(missing_packages))
        return False
    
    print("\n✅ All dependencies are installed!")
    return True

def main():
    """Main test runner"""
    print("🚀 Smart Tourist Safety System - Test Runner")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "check":
            check_dependencies()
        elif command == "api":
            run_api_tests()
        elif command == "specific":
            if len(sys.argv) > 2:
                test_file = sys.argv[2]
                run_specific_test(test_file)
            else:
                print("❌ Please specify a test file: python test_runner.py specific test_auth.py")
        else:
            print(f"❌ Unknown command: {command}")
            print("Available commands:")
            print("  check    - Check dependencies")
            print("  api      - Run API tests only")
            print("  specific - Run specific test file")
            print("  (no args) - Run all tests with coverage")
    else:
        # Run all tests
        if check_dependencies():
            run_tests()

if __name__ == "__main__":
    main()

