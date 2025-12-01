from jinja2 import Template 


def render_template(template_str:str,variables:dict) -> str :
    """Render text template with variable placeholders."""
    return Template(template_str).render(**variables)

    