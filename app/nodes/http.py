from jinja2 import Template
from app.nodes.base import Node

class HttpTriggerNode(Node):
    template = Template("""
@app.{{ method }}("{{ path }}")
async def handler({{ args }}):
    ctx = {
        "path": {},
        "query": {},
        "body": {
{% for name in body_keys %}
            "{{ name }}": {{ name }},
{% endfor %}
        },
        "vars": {}
    }
""")

    def generate(self):
        body = self.config.get("body_schema", {})
        args = ", ".join(f"{k}: {v}" for k, v in body.items())

        return self.template.render(
            method=self.config["method"].lower(),
            path=self.config["path"],
            args=args,
            body_keys=body.keys()
        )
