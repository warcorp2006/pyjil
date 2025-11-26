from jinja2 import Environment, select_autoescape, BaseLoader
from typing import List, Union
from.jil_models import BaseJob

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
    """
    Manages the Jinja2 environment and converts Python job models into JIL text.
    Uses trim_blocks and lstrip_blocks for clean, whitespace-controlled output.
    """
    def __init__(self):
        self.env = Environment(
            # Using from_string loader for embedded template in this example
            loader=BaseLoader(), 
            autoescape=select_autoescape(),
            trim_blocks=True, 
            lstrip_blocks=True  # Ensure clean indentation in generated file [10]
        )
        self.template = self.env.from_string(JIL_TEMPLATE)

    def render_job(self, job: BaseJob) -> str:
        """Renders a single job model to a JIL string."""
        # Use the job's attribute collection method to prepare the context
        context = {
            "job": job,
            "optional_attributes": job.to_jil_attributes()
        }
        return self.template.render(context)

    def render_batch(self, jobs: List) -> str:
        """Renders a list of jobs into a single JIL batch file string."""
        output = ""
        for job in jobs:
            output += self.render_job(job)
            output += "\n"  # Separator between jobs in the batch
        return output