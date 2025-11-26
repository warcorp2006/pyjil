"""pyjil package

Tiny example package with a simple greet() function and CLI entry point.
"""

__version__ = "0.1.0"

from .main import greet
from .models import Person, person_greeting
from .jil_models import (
	JILCondition,
	BaseJob,
	CmdJob,
	BoxJob,
	FileWatcherJob,
)

__all__ = [
	"greet",
	"Person",
	"person_greeting",
	"JILCondition",
	"BaseJob",
	"CmdJob",
	"BoxJob",
	"FileWatcherJob",
	"__version__",
]
