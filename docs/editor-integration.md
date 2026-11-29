# Editor integration

This guide shows how to format files from an editor with
`parglare-formatter`, including format on save. The VS Code setup below
was tested with the C example.

The formatter has no built-in languages, so you always give it a parser
function (`--parser`) and a rules file (`--rules`). See
[Command line usage](../README.md#command-line-usage).

## VS Code

VS Code has no formatter for custom languages, so use an extension that runs
an external command. This guide uses
[External formatters](https://marketplace.visualstudio.com/items?itemName=SteefH.external-formatters),
which sends the document to the command on stdin and replaces it with the
command's stdout.

### 1. Install the formatter

Install the release into a virtual environment, together with the parser
library of your language. For the C example:

```bash
python -m venv .releaseenv
source .releaseenv/bin/activate
pip install "parglare-formatter @ git+https://github.com/Tekisha/parglare-pretty-printing.git@v0.1.0"
pip install pycparser
```

Check that it works from any folder:

```bash
cd /tmp
parglare-formatter --help
```

### 2. Install the extension

In VS Code, press `Ctrl+P` and run:

```text
ext install SteefH.external-formatters
```

### 3. Configure it

Open `settings.json` (`Ctrl+Shift+P`, "Preferences: Open User Settings
(JSON)", or "Open Workspace Settings (JSON)" for one project only). The
extension does not expand variables such as `${workspaceFolder}`, so use
absolute paths.

If your parser function is installed in the same environment:

```json
"externalFormatters.globPatterns": {
    "**/*.mylang": {
        "command": "/path/to/.venv/bin/python",
        "arguments": [
            "-m", "parglare_formatter", "-",
            "--parser", "my_package.parse:parse",
            "--rules", "/path/to/formatting_rules.dsl"
        ]
    }
}
```

Use a glob such as `**/*.c` instead of a language id when you do not want to
take over a language that other tools already format.

### 4. Format on save

```json
"[c]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "SteefH.external-formatters"
}
```

Replace `[c]` with the language id of your files. Reload the window
(`Ctrl+Shift+P`, "Developer: Reload Window") after changing settings.

### Example: the C example from the repository

The `examples` package is not part of the installed distribution, so the
command adds the repository root to the import path first. Replace
`/path/to/repo` and `/path/to/.releaseenv` with your paths:

```json
"externalFormatters.globPatterns": {
    "**/*.c": {
        "command": "/path/to/.releaseenv/bin/python",
        "arguments": [
            "-c",
            "import sys; sys.path.insert(0, '/path/to/repo'); from parglare_formatter.cli import main; sys.exit(main(sys.argv[1:]))",
            "-",
            "--width", "80",
            "--parser", "examples.c_ast_example.c_parse:parse_c",
            "--rules", "/path/to/repo/examples/c_ast_example/formatting_rules.dsl"
        ]
    }
},
"[c]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "SteefH.external-formatters"
}
```

### Test it

1. Test the command in a terminal, from a folder other than the project root:

   ```bash
   printf 'int add(int a,int b){return a+b;}\n' | /path/to/.releaseenv/bin/python -c "import sys; sys.path.insert(0, '/path/to/repo'); from parglare_formatter.cli import main; sys.exit(main(sys.argv[1:]))" - --parser examples.c_ast_example.c_parse:parse_c --rules /path/to/repo/examples/c_ast_example/formatting_rules.dsl
   ```

   Expected output:

   ```c
   int add(int a, int b) {
       return (a + b);
   }
   ```

2. Open a `.c` file, run Format Document (`Ctrl+Shift+I`), then save.

## Limitations

- C files must be preprocessed and free of comments, because `pycparser`
  does not accept them. A C file with comments or `#include` is not
  formatted.
- Only the supported C subset is formatted (see the README).
- Each language needs its own glob entry with its own parser and rules.

![Format on save in VS Code](assets/example.gif)