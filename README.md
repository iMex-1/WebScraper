# WebScraper

A lightweight Python-based web scraping toolkit.

---

## 🧰 Features

* Clone full websites or just main pages.
* Two scripts included:

  * `site_cloner_full.py` — mirrors the entire site structure.
  * `site_cloner_mainpages.py` — scrapes only the main pages.
* Simple setup and minimal dependencies.

---

## ⚙️ Getting Started

### Prerequisites

* Python 3.x installed on your system.

### Installation

```bash
git clone https://github.com/iMex-1/WebScraper.git
cd WebScraper
# Install dependencies if required
pip install -r requirements.txt
```

### Usage

* To clone an entire site:

```bash
python site_cloner_full.py <URL>
```

* To clone only main pages:

```bash
python site_cloner_mainpages.py <URL>
```

> Replace `<URL>` with the target website address.

---

## 🎯 Use Cases

* Archive websites for offline browsing.
* Extract content for data analysis or backup.
* Educational tool to learn about site structure scraping.

---

## 📝 Notes & Limitations

* Respect website terms of service and `robots.txt`.
* Large websites may take significant time or resources.
* Dynamic JavaScript-heavy sites may not work fully.

---

## 📂 Project Structure

```
/WebScraper
│  README.md
│  site_cloner_full.py
│  site_cloner_mainpages.py
└── (other files)
```

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Submit a pull request describing your improvements.

---
