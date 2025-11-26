from jinja2 import Environment, select_autoescape, BaseLoader
from typing import List
from .jil_models import BaseJob

# In a real package, the template would be loaded from a file resource.
# For this demonstration, we use a multiline string template.
JIL_TEMPLATE = """ 
insert_job: {{ job.job_name }}
job_type: {{ job.job_type }}
machine: {{ job.machine }}
owner: {{ job.owner }}
{% if job.description -%}description: "{{ job.description }}"{% endif %}
{%- for key, value in job.optional_attributes.items() %}
{{ key }}: {{ value }}
{%- endfor %}
"""

class JILRenderer:
    """Manages the Jinja2 environment and converts Python job models into JIL text."""

    def __init__(self):
        self.env = Environment(
            # Using from_string loader for embedded template in this example
            loader=BaseLoader(),
            autoescape=select_autoescape(),
            trim_blocks=True,
            lstrip_blocks=True,  # Ensure clean indentation in generated file
        )
        self.template = self.env.from_string(JIL_TEMPLATE)

    def render_job(self, job: BaseJob) -> str:
        """Renders a single job model to a JIL string."""
        context = {
            "job": job,
            "optional_attributes": job.to_jil_attributes(),
        }
        # Jinja's `render` may be typed as Any by stubs; cast to str for mypy.
        return str(self.template.render(context))

    def render_batch(self, jobs: List[BaseJob]) -> str:
        """Renders a list of jobs into a single JIL batch file string."""
        output = ""
        for job in jobs:
            output += self.render_job(job)
            output += "\n"  # Separator between jobs in the batch
        return output
