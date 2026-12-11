# Türkçe Eş Anlamlı Sözlük

A Turkish synonym dictionary website, built as a static site with Python.
Live site: https://aysebyz5942.github.io/

## How it works**

- `import_wordnet.py` reads the Turkish WordNet XML and creates `words.db` (SQLite).
- `build.py` reads `words.db` and generates one HTML page per word into `dist/`.
- The site is deployed automatically to GitHub Pages with GitHub Actions.

## Build locally

    pip install jinja2
    python import_wordnet.py turkish_wordnet.xml
    python build.py
    python -m http.server -d dist

## Data and license

The data comes from Turkish WordNet (KeNet) by Starlang Software:
https://github.com/StarlangSoftware/TurkishWordNet

The data was modified: placeholder entries were removed, and the XML was
converted to SQLite and filtered into per-word pages.

This project is released under the GNU General Public License v3.0
(see the `LICENSE` file).

## Citation

    @inproceedings{bakay21,
      title={{T}urkish {W}ord{N}et {K}e{N}et},
      year={2021},
      author={O. Bakay and O. Ergelen and E. Sarmis and S. Yildirim and A. Kocabalcioglu and B. N. Arican and M. Ozcelik and E. Saniyar and O. Kuyrukcu and B. Avar and O. T. Y{\i}ld{\i}z},
      booktitle={Proceedings of GWC 2021}
    }