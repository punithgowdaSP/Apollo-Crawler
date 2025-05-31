# 🕸️ Web Crawler with Playwright (Python)

This is a Python-based web crawler built using [Playwright](https://playwright.dev/python/). It automates searching for multiple items on a website, navigates to results, scrapes required data, and saves everything into a CSV file.

---

## ⚙️ Requirements

- Python 3.8+
- pip
- Linux or macOS (tested on Ubuntu and macOS)

---

## macOS Installation and Run Steps

# 1. (Optional) Create and activate Python virtual environment

python3 -m venv venv
source venv/bin/activate

# 2. Install required Python packages

pip install playwright pandas

# 3. Install Playwright browsers

playwright install

# 4. Clone the repository (replace <repo-url> with actual URL)

git clone <repo-url>
cd <repo-folder>

# 5. Run the crawler

python crawler.py

# Notes:

# - You don't need to install Linux-specific system libraries on macOS.

# - If you encounter any errors, make sure Xcode command line tools are installed:

# xcode-select --install

## 📦 Installation Steps - ubuntu

sudo apt update
pip install playwright
playwright install
sudo apt install libflite1 libavif13 gstreamer1.0-plugins-base gstreamer1.0-plugins-good

python3 -m venv venv
source venv/bin/activate

pip install playwright pandas
playwright install

## Steps to Run

python crawler.py

### 1. Clone this repository

```bash





```
