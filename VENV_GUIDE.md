# Virtual Environment (venv) Guide

Panduan lengkap untuk menggunakan virtual environment pada LinkedIn Generator project.

## Apa itu Virtual Environment?

Virtual environment (venv) adalah isolated Python environment yang memungkinkan Anda menginstall packages terpisah untuk setiap project tanpa mengganggu Python system-wide.

### Keuntungan menggunakan venv:

1. **Isolation** - Dependencies project A tidak akan conflict dengan project B
2. **Reproducibility** - Environment yang sama di development dan production
3. **No Admin Rights** - Install packages tanpa administrator privileges
4. **Clean System** - System Python tetap bersih

---

## Quick Start

### Windows (PowerShell)

```powershell
# 1. Setup otomatis (recommended)
.\scripts\setup-venv.ps1

# 2. Activate venv
.\venv-activate.ps1

# 3. Verifikasi
which python  # Harus menunjuk ke .venv\Scripts\python.exe
```

### Linux/Mac

```bash
# 1. Setup otomatis (recommended)
bash scripts/setup-venv.sh

# 2. Activate venv
source venv-activate.sh

# 3. Verifikasi
which python  # Harus menunjuk ke .venv/bin/python
```

---

## Commands Reference

### Membuat venv baru

```bash
# Default
python -m venv .venv

# Dengan nama custom
python -m venv myenv

# Dengan system packages (tidak direkomendasikan)
python -m venv .venv --system-site-packages
```

### Activate venv

**Windows:**
```powershell
# PowerShell
.venv\Scripts\Activate.ps1
# atau
.\venv-activate.ps1

# Command Prompt
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
# Bash/Zsh
source .venv/bin/activate
# atau
source venv-activate.sh

# Fish
source .venv/bin/activate.fish
```

### Deactivate venv

```bash
deactivate
```

### Menghapus venv

```bash
# Windows
rmdir /s .venv

# Linux/Mac
rm -rf .venv
```

---

## Cara Kerja venv

### Struktur Directory

```
.venv/
├── bin/              # Linux/Mac executables
│   ├── activate      # Activation script
│   ├── python        # Python interpreter
│   └── pip           # Package installer
├── Scripts/          # Windows executables
│   ├── Activate.ps1  # PowerShell activation
│   ├── activate.bat  # CMD activation
│   ├── python.exe    # Python interpreter
│   └── pip.exe       # Package installer
└── Lib/              # Python packages
    └── site-packages/
```

### Bagaimana venv bekerja?

1. **Activation** - Mengubah `PATH` environment variable untuk menunjuk ke venv
2. **Python interpreter** - Menggunakan Python dari venv, bukan system
3. **Packages** - Menginstall packages ke `Lib/site-packages` dalam venv
4. **Deactivation** - Mengembalikan `PATH` ke original

---

## Workflow Sehari-hari

### Development Workflow

```bash
# 1. Activate venv
source venv-activate.sh  # atau .\venv-activate.ps1

# 2. Install new package
pip install package-name

# 3. Update requirements.txt
pip freeze > requirements.txt

# 4. Run application
python -m uvicorn linkedin_generator.main:app --reload

# 5. Run tests
python -m pytest tests/ -v

# 6. Deactivate (optional)
deactivate
```

### New Team Member Workflow

```bash
# 1. Clone repo
git clone <repo>
cd linkedin-generator

# 2. Setup venv
python -m venv .venv

# 3. Activate venv
source .venv/bin/activate  # atau .venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements-dev.txt

# 5. Setup environment
cp .env.example .env
# Edit .env

# 6. Run tests
python -m pytest tests/ -v
```

---

## Troubleshooting

### "Python not found" setelah activate

```bash
# Pastikan venv dibuat dengan benar
python -m venv .venv --clear

# Activate lagi
source .venv/bin/activate
```

### Permission denied (Linux/Mac)

```bash
# Berikan permission execute
chmod +x .venv/bin/activate
chmod +x venv-activate.sh

# Activate lagi
source venv-activate.sh
```

### Execution Policy (Windows PowerShell)

```powershell
# Jika error: "cannot be loaded because running scripts is disabled"
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Atau activate dengan cara lain
.venv\Scripts\activate.bat  # dari CMD
# kemudian jalankan PowerShell dari situ
```

### Packages tidak terdeteksi

```bash
# Pastikan venv aktif
which python  # Harus menunjuk ke .venv

# Reinstall packages
pip install -r requirements.txt

# Jika masih bermasalah, recreate venv
rm -rf .venv
python -m venv .venv
pip install -r requirements.txt
```

### Conflict dengan global packages

```bash
# Jangan gunakan --system-site-packages
# Buat venv baru tanpa flag tersebut
python -m venv .venv

# Install ulang
pip install -r requirements.txt
```

---

## Best Practices

### 1. Selalu gunakan venv

Jangan pernah install packages ke system Python langsung.

### 2. Commit requirements.txt

```bash
# Update setelah install package baru
pip freeze > requirements.txt

# Commit ke repo
git add requirements.txt
git commit -m "Add new dependency: package-name"
```

### 3. Ignore venv directory

Pastikan `.venv/` di `.gitignore`:

```gitignore
# Environments
.venv/
venv/
ENV/
```

### 4. Document Python version

Tulis di `README.md`:
```markdown
- Python 3.10+
```

### 5. Gunakan exact versions

Di `requirements.txt`:
```
fastapi==0.115.0
# daripada
fastapi>=0.115.0
```

### 6. Pisahkan dev dependencies

```
requirements.txt         # Production dependencies
requirements-dev.txt     # Development dependencies
```

---

## VS Code Integration

### Select Python Interpreter

1. Buka Command Palette: `Ctrl+Shift+P`
2. Type: "Python: Select Interpreter"
3. Pilih: `./.venv/bin/python` atau `.venv\Scripts\python.exe`

### Auto-activate venv

VS Code akan otomatis activate venv saat membuka terminal.

### Settings.json

```json
{
  "python.defaultInterpreterPath": "./.venv/bin/python",
  "python.terminal.activateEnvironment": true
}
```

---

## PyCharm Integration

### Configure Interpreter

1. File → Settings → Project → Python Interpreter
2. Klik gear icon → Add
3. Pilih "Existing environment"
4. Browse ke `.venv/bin/python`

### Auto-activation

PyCharm akan otomatis menggunakan interpreter dari venv.

---

## Production Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY src/ ./src/

CMD ["python", "-m", "uvicorn", "linkedin_generator.main:app", "--host", "0.0.0.0"]
```

### VPS/Cloud

```bash
# SSH ke server
ssh user@server

# Clone repo
git clone <repo>
cd linkedin-generator

# Setup venv
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
export OPENCODE_API_KEY="your-key"

# Run dengan Gunicorn
gunicorn linkedin_generator.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

---

## Comparison: venv vs Poetry

| Feature | venv + pip | Poetry |
|---------|-----------|--------|
| Learning Curve | Low | Medium |
| Dependency Resolution | Basic | Advanced |
| Lock File | requirements.txt | poetry.lock |
| Virtual Env | Manual | Auto |
| Package Publishing | Manual | Built-in |
| Speed | Fast | Slower |
| Community | Very Large | Growing |

**Rekomendasi:** Gunakan venv + pip untuk simplicity, Poetry untuk complex dependency management.

---

## Resources

- [Python venv Documentation](https://docs.python.org/3/library/venv.html)
- [Virtual Environments Guide](https://realpython.com/python-virtual-environments-a-primer/)
- [pip Documentation](https://pip.pypa.io/en/stable/)
