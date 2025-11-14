# 🔧 Troubleshooting Guide - Yufi Chatbot

## ❌ PyTorch DLL Import Error (Windows)

### Error Message:
```
OSError: [WinError 1114] Devingen bağlantı kitaplığını (DLL) başlatma işlemi başarısız.
Error loading "...\torch\lib\c10.dll" or one of its dependencies.
```

### 🎯 Root Cause:
This error occurs when PyTorch cannot load its DLL dependencies on Windows. Common causes:
1. Missing Microsoft Visual C++ Redistributables
2. Incompatible PyTorch installation (CUDA vs CPU)
3. Corrupted PyTorch installation
4. Conflicting DLL versions

---

## ✅ Solution Methods

### **Method 1: Install Visual C++ Redistributables (RECOMMENDED)**

**Step 1:** Download and install Microsoft Visual C++ Redistributables

Download from: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist

Install **both**:
- ✅ vc_redist.x64.exe (64-bit)
- ✅ vc_redist.x86.exe (32-bit)

**Step 2:** Restart your computer

**Step 3:** Try running the application again
```bash
python apiv4.py
```

---

### **Method 2: Reinstall PyTorch (CPU Version)**

**Step 1:** Completely uninstall PyTorch
```bash
pip uninstall torch torchvision torchaudio -y
```

**Step 2:** Install PyTorch CPU version (official)
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Step 3:** Reinstall sentence-transformers
```bash
pip install sentence-transformers --upgrade
```

**Step 4:** Test the import
```bash
python -c "import torch; print(torch.__version__)"
```

---

### **Method 3: Fresh Virtual Environment**

**Step 1:** Create a new virtual environment
```bash
# Using venv
python -m venv yufi_env

# Activate it
yufi_env\Scripts\activate
```

**Step 2:** Upgrade pip
```bash
python -m pip install --upgrade pip
```

**Step 3:** Install dependencies using requirements.txt
```bash
pip install -r requirements.txt
```

**Step 4:** Install PyTorch CPU version separately
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Step 5:** Run the application
```bash
python apiv4.py
```

---

### **Method 4: Use conda (Alternative Package Manager)**

If pip methods fail, try using conda:

**Step 1:** Install Anaconda or Miniconda
Download from: https://www.anaconda.com/download

**Step 2:** Create conda environment
```bash
conda create -n yufi_chatbot python=3.10
conda activate yufi_chatbot
```

**Step 3:** Install PyTorch via conda
```bash
conda install pytorch torchvision torchaudio cpuonly -c pytorch
```

**Step 4:** Install other dependencies
```bash
pip install chromadb sentence-transformers google-generativeai PyPDF2 python-docx
```

---

## 🔍 Diagnostic Commands

Check your Python and package versions:

```bash
# Python version
python --version

# PyTorch version and build
python -c "import torch; print(torch.__version__); print(torch.__config__.show())"

# Check if CUDA is available (should be False for CPU build)
python -c "import torch; print('CUDA Available:', torch.cuda.is_available())"

# Check sentence-transformers
python -c "from sentence_transformers import SentenceTransformer; print('OK')"
```

---

## 📋 System Requirements

### Minimum Requirements:
- **OS:** Windows 10 or later (64-bit)
- **Python:** 3.8 - 3.11 (3.10 recommended)
- **RAM:** 4GB minimum, 8GB recommended
- **Disk Space:** 3GB for dependencies

### Required Software:
- ✅ Python 3.10
- ✅ Microsoft Visual C++ Redistributables 2015-2022
- ✅ pip (latest version)

---

## 🚨 Still Having Issues?

### Option 1: Use CPU-only PyTorch
Add this at the top of apiv4.py (before imports):
```python
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Force CPU usage
```

### Option 2: Check for conflicting installations
```bash
pip list | findstr torch
```

Uninstall ALL PyTorch-related packages:
```bash
pip freeze | findstr torch > torch_packages.txt
pip uninstall -r torch_packages.txt -y
```

Then reinstall fresh:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers
```

### Option 3: Check DLL dependencies
Use **Dependency Walker** tool:
1. Download: https://www.dependencywalker.com/
2. Open `c10.dll` from your torch installation
3. Check for missing dependencies

---

## 📞 Additional Help

If none of these solutions work:

1. **Check Python version:** Ensure you're using Python 3.8-3.11
   ```bash
   python --version
   ```

2. **Update pip and setuptools:**
   ```bash
   python -m pip install --upgrade pip setuptools wheel
   ```

3. **Check for antivirus interference:** Some antivirus software blocks DLL loading

4. **Run as Administrator:** Try running PowerShell/CMD as administrator

5. **System PATH:** Ensure Python is in your system PATH

---

## ✅ Quick Fix Summary

For most users, this 3-step process works:

```bash
# Step 1: Install Visual C++ Redistributables
# Download and install from Microsoft

# Step 2: Reinstall PyTorch
pip uninstall torch torchvision torchaudio -y
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Step 3: Reinstall sentence-transformers
pip install sentence-transformers --upgrade
```

**Then restart your computer and try again!**

---

## 🇹🇷 Türkçe Özet

### Hızlı Çözüm:
1. **Visual C++ Redistributables yükleyin** (2015-2022 sürümleri)
2. **PyTorch'u kaldırıp yeniden yükleyin** (CPU versiyonu)
   ```bash
   pip uninstall torch torchvision torchaudio -y
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```
3. **Bilgisayarınızı yeniden başlatın**

### Sorun Devam Ediyorsa:
- Yeni bir sanal ortam (virtual environment) oluşturun
- Conda kullanmayı deneyin
- Python 3.10 kullandığınızdan emin olun
