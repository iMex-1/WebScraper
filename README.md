WebScraper

A lightweight Python-based web scraping toolkit.

🧰 Features

Clone full websites or just main pages.

Two scripts included:

site_cloner_full.py — to mirror entire site structure.

site_cloner_mainpages.py — to scrape only the main pages.

Simple setup, minimal dependencies.

⚙️ Getting Started
Prerequisites

Make sure you have Python (3.x) installed.

Installation

Clone the repository and install required libraries (if any):

git clone https://github.com/iMex-1/WebScraper.git
cd WebScraper
# install dependencies, e.g.:
pip install -r requirements.txt

Usage

To clone an entire site:

python site_cloner_full.py <URL>


To clone only main pages:

python site_cloner_mainpages.py <URL>


Replace <URL> with the target website address.

🎯 Use Cases

Archive websites for offline browsing.

Extract content for data analysis or backup.

Educational tool to learn about site‑structure scraping.

📝 Notes & Limitations

Be mindful of the target website’s terms of service and robots.txt.

Large websites may take significant time or resources.

The tool may not handle dynamic JavaScript‑heavy sites out of the box.

📂 Project Structure
/WebScraper
│  README.md
│  site_cloner_full.py
│  site_cloner_mainpages.py
└── (other files)

🤝 Contributing

Contributions are welcome!

Fork the repo.

Create a new branch.

Make your changes.

Submit a pull request describing your improvement.
