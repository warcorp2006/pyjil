from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

# --- DSL Core: JIL Condition Builder ---

class JILCondition:
    """
    A DSL component using operator overloading to build complex JIL condition strings.
    This structure ensures dependency logic is defined using natural Python syntax.
    """
    def __init__(self, expression_string: str):
        self.expression_string = expression_string

    @classmethod
    def success(cls, job_name: str) -> 'JILCondition':
        """Represents a successful completion dependency: s(job_name)"""
        return cls(f"s({job_name})")

    @classmethod
    def failure(cls, job_name: str) -> 'JILCondition':
        """Represents a failed completion dependency: f(job_name)"""
        return cls(f"f({job_name})")

    @classmethod
    def terminated(cls, job_name: str) -> 'JILCondition':
        """Represents a terminated status dependency: t(job_name)"""
        return cls(f"t({job_name})")
    
    # Operator Overloading: Use bitwise operators for logical operations
    
    def __and__(self, other: 'JILCondition') -> 'JILCondition':
        """Overloads the & operator (Bitwise AND) for JIL 'AND' logic."""
        return JILCondition(f"({self.expression_string} & {other.expression_string})")

    def __or__(self, other: 'JILCondition') -> 'JILCondition':
        """Overloads the | operator (Bitwise OR) for JIL 'OR' logic."""
        return JILCondition(f"({self.expression_string} | {other.expression_string})")

    def __repr__(self):
        """Returns the final JIL-formatted condition string."""
        return self.expression_string

    def __str__(self) -> str:
        """String form of the condition (same as repr)."""
        return self.expression_string

# --- Base Model and Job Definitions ---

class BaseJob(BaseModel):
    """
    Base class for all AutoSys jobs, providing common attributes and Pydantic validation.
    """
    job_name: str = Field(min_length=1, max_length=30, description="The unique name of the job.")  # [4]
    job_type: str = Field(min_length=1, description="The JIL job type (e.g., CMD, BOX, FW).")
    machine: str = Field(min_length=1, description="The machine where the job executes.")
    owner: str = Field(default="default_user", description="The OS user who owns the job.")

    # Optional Common Attributes
    description: Optional[str] = None
    condition: Optional[JILCondition] = None
    date_conditions: Optional[int] = None
    days_of_week: Optional[str] = None
    start_times: Optional[str] = None
    std_out_file: Optional[str] = None
    std_err_file: Optional[str] = None
    alarm_if_fail: Optional[int] = None
    n_retrys: Optional[int] = None  # [5]

    @property
    def retries(self) -> Optional[int]:
        """Backwards-compatible property name for `n_retrys` spelled correctly.

        Prefer using `n_retrys` for compatibility with existing data, but new
        code can read `retries`.
        """
        return self.n_retrys

    # Model configuration for extra fields
    model_config = {
        # Prevents accidental typos in common attributes
        "extra": "forbid",
        # Allow arbitrary/non-pydantic types (like JILCondition) in fields
        "arbitrary_types_allowed": True,
        "populate_by_name": True,
    }
    
    def to_jil_attributes(self) -> Dict[str, Any]:
        """Collects all set attributes (excluding core mandatory fields) for rendering."""
        data = {}
        # Convert Pydantic model to dictionary, excluding core fixed attributes
        excluded_fields = {'job_name', 'job_type', 'machine', 'owner'}
        
        for field_name, value in self.model_dump(exclude_defaults=True).items():
            if field_name not in excluded_fields and value is not None:
                # If the value is a JILCondition object, use its string representation
                if isinstance(value, JILCondition):
                    data[field_name] = str(value)
                else:
                    data[field_name] = value
        return data

class CmdJob(BaseJob):
    """
    Command job type (CMD). Executes commands or scripts.
    Requires 'command' attribute.
    """
    job_type: str = Field(default="CMD", description="Job type is CMD.")
    command: str = Field(min_length=1, description="The command or script to execute.") # Mandatory for CMD job
    
    # CMD-specific attributes
    shell: Optional[str] = None
    success_codes: Optional[str] = None
    
    def to_jil_attributes(self) -> Dict[str, Any]:
        """Includes 'command' in the attribute list for rendering."""
        attrs = super().to_jil_attributes()
        attrs['command'] = self.command
        if self.shell is not None:
            attrs['shell'] = self.shell
        if self.success_codes is not None:
            attrs['success_codes'] = self.success_codes
        return attrs

class BoxJob(BaseJob):
    """
    Box job type (BOX). Container for other jobs.
    """
    job_type: str = Field(default="BOX", description="Job type is BOX.")
    # No extra required attributes beyond BaseJob

class FileWatcherJob(BaseJob):
    """
    File Watcher job type (FW). Monitors for the presence or size of a file.
    Requires 'watch_file' attribute.
    """
    job_type: str = Field(default="FW", description="Job type is FW.")
    watch_file: str = Field(min_length=1, description="The path and filename to monitor.") # [6, 7]
    
    # FW-specific attributes
    watch_interval: Optional[int] = None
    min_file_size: Optional[int] = None
    
    def to_jil_attributes(self) -> Dict[str, Any]:
        """Includes 'watch_file' and other FW-specific attributes."""
        attrs = super().to_jil_attributes()
        attrs['watch_file'] = self.watch_file
        if self.watch_interval is not None:
            attrs['watch_interval'] = self.watch_interval
        if self.min_file_size is not None:
            attrs['min_file_size'] = self.min_file_size
        return attrs