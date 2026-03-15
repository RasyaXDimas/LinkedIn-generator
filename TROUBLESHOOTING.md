# Troubleshooting Guide

Panduan lengkap untuk mengatasi error dan masalah pada LinkedIn Generator.

## Table of Contents

1. [Import Errors](#import-errors)
2. [ModuleNotFoundError](#modulenotfounderror)
3. [Virtual Environment Issues](#virtual-environment-issues)
4. [Test Failures](#test-failures)
5. [Environment Variable Issues](#environment-variable-issues)

---

## Import Errors

### Error: `ModuleNotFoundError: No module named 'linkedin_generator'`

#### Penyebab

Error ini terjadi ketika Python tidak dapat menemukan package `linkedin_generator`. Penyebab umum:

1. **Belum activate virtual environment**
2. **Package belum diinstall dalam editable mode**
3. **Running test dari directory yang salah**
4. **Python yang digunakan bukan dari venv**

#### Solusi

**Step 1: Verifikasi lokasi**

Pastikan Anda berada di project root directory:

```bash
# Windows
pwd  # Harus menunjukkan ...\linkedin-generator

# Linux/Mac
pwd  # Harus menunjukkan .../linkedin-generator
```

**Step 2: Check virtual environment**

```bash
# Windows PowerShell
$env:VIRTUAL_ENV  # Harus menunjukkan path ke .venv

# Linux/Mac
echo $VIRTUAL_ENV  # Harus menunjukkan path ke .venv
```

Jika tidak ada output, **venv belum aktif**.

**Step 3: Activate virtual environment**

```bash
# Windows
.\venv-activate.ps1

# Linux/Mac
source venv-activate.sh
```

**Step 4: Verify Python path**

```bash
which python  # Windows: (Get-Command python).Source
# Output harus menunjukkan ke .venv/bin/python atau .venv\Scripts\python.exe
```

**Step 5: Check package installation**

```bash
pip show linkedin-generator
```

Jika tidak terinstall:

```bash
pip install -e .
```

**Step 6: Run diagnostic script**

```bash
# Windows
.\scripts\check-setup.ps1

# Linux/Mac
bash scripts/check-setup.sh
```

---

## ModuleNotFoundError

### Error: `No module named 'pytest'` atau module lain

#### Penyebab
Dependencies belum terinstall di venv.

#### Solusi

```bash
# Pastikan venv aktif
# Windows: .\venv-activate.ps1
# Linux/Mac: source venv-activate.sh

# Install dependencies
pip install -r requirements-dev.txt

# Atau install dalam editable mode (include all deps)
pip install -e .
```

---

## Virtual Environment Issues

### Error: `cannot be loaded because running scripts is disabled`

#### Windows PowerShell Execution Policy

```powershell
# Check current policy
Get-ExecutionPolicy

# Set policy untuk CurrentUser (recommended)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Atau activate tanpa changing policy
.venv\Scripts\activate.bat  # dari CMD
# kemudian jalankan PowerShell dari CMD
```

### Error: `Permission denied` saat activate (Linux/Mac)

```bash
# Berikan permission
chmod +x .venv/bin/activate
chmod +x venv-activate.sh

# Activate lagi
source venv-activate.sh
```

### Error: Venv sudah aktif tapi package tidak ditemukan

```bash
# Check apakah package terinstall di venv ini
pip list | grep linkedin

# Jika tidak ada, install
pip install -e .

# Jika ada tapi masih error, reinstall
pip uninstall linkedin-generator -y
pip install -e .
```

---

## Test Failures

### Error: `ImportError while loading conftest`

```
ImportError while loading conftest '.../tests/conftest.py'.
tests\conftest.py:13: in <module>
    from linkedin_generator.config import Settings
E   ModuleNotFoundError: No module named 'linkedin_generator'
```

#### Solusi Cepat

```bash
# 1. Pastikan di project root
cd linkedin-generator

# 2. Activate venv
# Windows:
.\venv-activate.ps1
# Linux/Mac:
source venv-activate.sh

# 3. Install package dalam editable mode
pip install -e .

# 4. Verifikasi install
python -c "from linkedin_generator.config import Settings; print('OK')"

# 5. Run test
python -m pytest tests/unit -v
```

#### Solusi Alternatif (tanpa editable install)

Jika `pip install -e .` tidak work, tambahkan path manual:

```bash
# Windows PowerShell
$env:PYTHONPATH = "${pwd}\src;${env:PYTHONPATH}"

# Linux/Mac
export PYTHONPATH="${PWD}/src:${PYTHONPATH}"

# Run test
python -m pytest tests/ -v
```

---

## Environment Variable Issues

### Error: `validation error for Settings` / `OPENCODE_API_KEY`

```
pydantic.error_wrappers.ValidationError: 1 validation error for Settings
OPENCODE_API_KEY
  field required (type=value_error.missing)
```

#### Solusi

**Option 1: Create .env file**

```bash
# Copy template
cp .env.example .env  # Linux/Mac
copy .env.example .env  # Windows

# Edit .env dan tambahkan API key
OPENCODE_API_KEY=your_actual_api_key_here
```

**Option 2: Set environment variable directly**

```bash
# Windows PowerShell
$env:OPENCODE_API_KEY="your_actual_api_key_here"

# Windows CMD
set OPENCODE_API_KEY=your_actual_api_key_here

# Linux/Mac
export OPENCODE_API_KEY="your_actual_api_key_here"
```

**Option 3: Pass saat run pytest**

```bash
# Windows PowerShell
$env:OPENCODE_API_KEY="test-key"; python -m pytest tests/ -v

# Linux/Mac
OPENCODE_API_KEY="test-key" python -m pytest tests/ -v
```

---

## Common Fixes Checklist

Jika mengalami error, ceklist ini:

- [ ] Berada di project root directory (`linkedin-generator/`)
- [ ] Virtual environment aktif (`echo $VIRTUAL_ENV` atau `$env:VIRTUAL_ENV`)
- [ ] Package terinstall (`pip show linkedin-generator`)
- [ ] Dependencies terinstall (`pip list | grep pytest`)
- [ ] `.env` file exists (`ls .env` atau `dir .env`)
- [ ] Run command yang benar (`python -m pytest tests/`)

---

## Diagnostic Commands

Jika masih bermasalah, jalankan command ini dan perhatikan output:

```bash
# 1. Check Python
python --version
which python  # atau (Get-Command python).Source di Windows

# 2. Check venv
python -c "import sys; print(sys.prefix)"
# Output harus mengandung '.venv'

# 3. Check package
python -c "import linkedin_generator; print(linkedin_generator.__file__)"

# 4. Check imports
python -c "from linkedin_generator.config import Settings; print('OK')"

# 5. Check pytest
python -m pytest --version

# 6. Run diagnostic script
# Windows:
.\scripts\check-setup.ps1
# Linux/Mac:
bash scripts/check-setup.sh
```

---

## Getting Help

Jika masalah masih persist:

1. **Run diagnostic script** dan copy output
2. **Create issue** dengan informasi:
   - OS (Windows/Mac/Linux)
   - Python version
   - Output dari diagnostic script
   - Full error message
   - Steps yang sudah dicoba

---

## Prevention

Untuk mencegah error di masa depan:

1. **Selalu activate venv sebelum kerja**
   ```bash
   source venv-activate.sh  # atau .\venv-activate.ps1
   ```

2. **Gunakan Makefile commands**
   ```bash
   make test  # auto-check venv
   make run   # auto-check venv
   ```

3. **Add venv activation ke shell startup** (optional)
   ```bash
   # .bashrc atau .zshrc
   alias lg="cd /path/to/linkedin-generator && source venv-activate.sh"
   ```

4. **VS Code: Set default interpreter**
   - Bukan Command Palette: `Ctrl+Shift+P`
   - Pilih: "Python: Select Interpreter"
   - Pilih: `./.venv/bin/python`
