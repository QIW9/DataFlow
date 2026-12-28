import re

from dataflow.utils.registry import PROMPT_REGISTRY
from dataflow.core.prompt import PromptABC

@PROMPT_REGISTRY.register()
class FormatStrPrompt(PromptABC):
    """
    Only the f_str_template needs to be provided.
    - Automatically parses the required fields from the template (self.fields)
    - build_prompt(**kwargs) renders directly using kwargs
    - on_missing: 'raise' | 'empty', controls behavior when fields are missing
    """
    def __init__(self, f_str_template: str = "{input_text}", on_missing: str = "raise"):
        self.f_str_template = f_str_template
        if on_missing not in ("raise", "empty"):
            raise ValueError("on_missing must be 'raise' or 'empty'")
        self.on_missing = on_missing

        # Match named fields without interpreting JSON examples or expressions.
        self.fields = tuple(dict.fromkeys(self._field.findall(f_str_template)))

    _field = re.compile(r"(?<!\{)\{([^\W\d]\w*)\}(?!\})")

    def build_prompt(self, need_fields=None, **kwargs):
        # Retain the positional field argument for existing operators. Missing
        # bindings also include names that occur only in the template.
        missing = [name for name in self.fields if name not in kwargs]
        if missing and self.on_missing == "raise":
            raise KeyError(f"Missing fields for prompt: {missing}")
        return self._field.sub(lambda match: str(kwargs.get(match.group(1), "")), self.f_str_template)
