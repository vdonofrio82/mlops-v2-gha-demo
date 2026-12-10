import os
import re
import sys
from pathlib import Path

import yaml


def read_config(path):
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict) or not isinstance(config.get("variables"), dict):
        raise ValueError("Expected a variables mapping")
    variables = config["variables"]

    def text(name, pattern, placeholders=None):
        value = variables.get(name)
        if placeholders and value == placeholders[0]:
            value = placeholders[1]
        if not isinstance(value, str) or not re.fullmatch(pattern, value):
            raise ValueError(f"Invalid or missing {name}")
        return value

    namespace = text("namespace", r"[a-z0-9-]+")
    postfix = text("postfix", r"[a-z0-9-]+")
    environment = text("environment", r"[a-z0-9-]+")
    location = text("location", r"[a-z0-9]+")
    workingdir = text("terraform_workingdir", r"[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*")
    if not (path.parent / workingdir).is_dir():
        raise ValueError("terraform_workingdir does not exist")

    outputs = {
        "namespace": namespace,
        "postfix": postfix,
        "environment": environment,
        "location": location,
        "terraform_version": text("terraform_version", r"\d+\.\d+\.\d+"),
        "terraform_workingdir": workingdir,
        "terraform_st_resource_group": text(
            "terraform_st_resource_group",
            r"[a-zA-Z0-9_.()-]{1,90}(?<!\.)",
            ("rg-$(namespace)-$(postfix)$(environment)-tf", f"rg-{namespace}-{postfix}{environment}-tf"),
        ),
        "terraform_st_storage_account": text(
            "terraform_st_storage_account",
            r"[a-z0-9]{3,24}",
            ("st$(namespace)$(postfix)$(environment)tf", f"st{namespace}{postfix}{environment}tf"),
        ),
        "terraform_st_container_name": text(
            "terraform_st_container_name", r"(?=.{3,63}$)[a-z0-9]+(?:-[a-z0-9]+)*"
        ),
        "terraform_st_key": text("terraform_st_key", r"[a-zA-Z0-9_.:/-]{1,1024}"),
    }
    for name in ("enable_aml_computecluster", "enable_monitoring"):
        value = variables.get(name)
        if type(value) is not bool:
            raise ValueError(f"{name} must be an unquoted YAML boolean")
        outputs[name] = str(value).lower()
    return outputs


if __name__ == "__main__":
    try:
        outputs = read_config(Path(sys.argv[1]))
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as stream:
            for key, value in outputs.items():
                stream.write(f"{key}={value}\n")
    except (OSError, ValueError, yaml.YAMLError) as error:
        sys.exit(f"Invalid infrastructure configuration: {error}")
