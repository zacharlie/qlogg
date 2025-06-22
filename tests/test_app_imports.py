"""Test application startup and import validation."""

import subprocess
import sys

import pytest


def test_app_imports_successfully():
    """Test that the application imports without errors."""
    try:
        # Run the import test as a subprocess to avoid side effects
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "from app import app; print('App imports successfully')",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        # Check if the command succeeded
        assert result.returncode == 0, f"Import failed with error: {result.stderr}"

        # Check if success message is in output
        assert (
            "App imports successfully" in result.stdout
        ), "Success message not found in output"

        print(f"✅ Test passed: {result.stdout.strip()}")

    except subprocess.TimeoutExpired:
        pytest.fail("Import test timed out after 30 seconds")
    except Exception as e:
        pytest.fail(f"Import test failed with exception: {e}")


def test_app_basic_attributes():
    """Test that the imported app has expected attributes."""
    try:
        from app import app

        # Check app is a FastAPI instance
        assert hasattr(app, "title"), "App missing title attribute"
        assert hasattr(app, "version"), "App missing version attribute"
        assert hasattr(app, "include_router"), "App missing include_router method"

        print("✅ App has expected FastAPI attributes")

    except ImportError as e:
        pytest.fail(f"Failed to import app: {e}")
    except Exception as e:
        pytest.fail(f"App validation failed: {e}")


def test_app_configuration():
    """Test that app is properly configured."""
    try:
        from app import app

        # Check basic configuration
        assert app.title, "App title is empty"
        assert app.version, "App version is empty"

        # Check that routers are included (should have routes)
        assert len(app.routes) > 0, "No routes found in app"

        print(f"✅ App configured with {len(app.routes)} routes")

    except ImportError as e:
        pytest.fail(f"Failed to import app: {e}")
    except Exception as e:
        pytest.fail(f"App configuration test failed: {e}")


if __name__ == "__main__":
    """Run tests directly for development."""
    print("Running application import validation tests...")

    try:
        test_app_imports_successfully()
        test_app_basic_attributes()
        test_app_configuration()
        print("\n✅ All import validation tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
