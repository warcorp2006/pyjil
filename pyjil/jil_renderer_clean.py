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
            loader=BaseLoader(),
            autoescape=select_autoescape(),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.template = self.env.from_string(JIL_TEMPLATE)

    def render_job(self, job: BaseJob) -> str:
        context = {
            "job": job,
            "optional_attributes": job.to_jil_attributes(),
        }
        return str(self.template.render(context))

    def render_batch(self, jobs: List[BaseJob]) -> str:
        output = ""
        for job in jobs:
            output += self.render_job(job)
            output += "\n"
        return output
