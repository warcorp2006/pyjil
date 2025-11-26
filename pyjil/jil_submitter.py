import subprocess
from typing import Tuple, Optional, List, Union

from .jil_models import BaseJob
from .jil_renderer_clean import JILRenderer

# --- Custom Exceptions for Robust Error Handling ---

class JILSubmissionError(Exception):
    """Raised when the JIL submission process returns a non-zero exit code."""
    def __init__(self, message: str, stdout: str, stderr: str):
        super().__init__(message)
        self.stdout = stdout
        self.stderr = stderr

class JILSubmittor:
    """Manages the submission and validation of JIL code using the external 'jil' CLI."""

    def __init__(self, renderer: Optional[JILRenderer] = None):
        self.renderer = renderer or JILRenderer()

    def _execute_jil(self, jil_string: str, args: Optional[List[str]] = None) -> Tuple[str, str]:
        """
        Executes the jil utility securely using subprocess.run().
        
        :param jil_string: The JIL content to submit or validate.
        :param args: Additional arguments for the 'jil' command (e.g., ['-v', 'syntax']).
        :return: Tuple of (stdout, stderr).
        :raises JILSubmissionError: If the command returns a non-zero exit code.
        """
        command = ['jil'] + (args or [])  # Prepares the command list, e.g., ['jil', '-v', 'syntax']
        
        try:
            # Use subprocess.run for secure execution (shell=False) and fail-fast (check=True) [11]
            result = subprocess.run(
                command,
                input=jil_string,
                capture_output=True,
                check=True,  # Raises CalledProcessError on non-zero exit code
                encoding='utf-8',
                shell=False,  # CRITICAL: Prevents shell injection [12]
            )
            return result.stdout.strip(), result.stderr.strip()
            
        except subprocess.CalledProcessError as e:
            # Capture diagnostic information from failed process [13]
            raise JILSubmissionError(
                f"JIL command failed with return code {e.returncode}. See logs for details.",
                stdout=e.stdout.strip(),
                stderr=e.stderr.strip()
            ) from e

    def validate_syntax(self, job: Union[BaseJob, List[BaseJob]]) -> Tuple[str, str]:
        """
        Generates JIL and validates syntax against the AutoSys environment.
        Uses `jil -v syntax` which does not commit definitions.[14]
        """
        jil_string = self.renderer.render_batch(job if isinstance(job, list) else [job])
        print(f"Validating {len(jil_string.splitlines())} lines of JIL...")
        return self._execute_jil(jil_string, ['-v', 'syntax'])

    def submit(self, job: Union[BaseJob, List[BaseJob]]) -> Tuple[str, str]:
        """
        Generates JIL and submits it to the AutoSys database.
        """
        jil_string = self.renderer.render_batch(job if isinstance(job, list) else [job])
        print(f"Submitting {len(jil_string.splitlines())} lines of JIL...")
        # Note: No extra arguments needed for insertion via script redirection [15, 16]
        return self._execute_jil(jil_string, [])

# Note: key components (models) are exported from package `pyjil.__init__`.