"""Patch to fix pkg_resources issue in Python 3.12"""
import sys

# Create a dummy pkg_resources module to satisfy imports
class DummyPkgResources:
    def __getattr__(self, name):
        return lambda *args, **kwargs: None

sys.modules['pkg_resources'] = DummyPkgResources()
