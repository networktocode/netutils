"""Generate the code reference page."""

from pathlib import Path

import mkdocs_gen_files

PACKAGE = "netutils"

modules = set()
for file_path in Path(PACKAGE).rglob("*.py"):
    parts = list(file_path.with_suffix("").parts)
    if parts[-1] == "__main__":
        continue
    if parts[-1] == "__init__":
        parts = parts[:-1]
    modules.add(".".join(parts))

with mkdocs_gen_files.open("dev/code_reference.md", "w") as fd:
    print("# Code Reference\n", file=fd)
    for module in sorted(modules):
        print(f"::: {module}\n", file=fd)

# The page is generated, so "edit this page" should lead to this script.
mkdocs_gen_files.set_edit_path("dev/code_reference.md", "generate_code_reference_pages.py")
