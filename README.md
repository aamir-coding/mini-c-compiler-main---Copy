# Mini-C Compiler

This project is a teaching compiler for a Mini-C-like language.

## Run

Run the full pipeline:

```powershell
python compiler.py test_program.mc
```

Run individual stages:

```powershell
python compiler.py --stage lexer test_program.mc
python compiler.py --stage parser test_program.mc
python compiler.py --stage semantic test_program.mc
python compiler.py --stage ir test_program.mc
```

## Generated files

The compiler writes these outputs for a source file such as `test_program.mc`:

- `test_program_output.txt`
- `test_program_report.html`

These generated files are ignored by Git through `.gitignore`.
