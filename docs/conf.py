"""Sphinx configuration of the planmpc documentation."""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.abspath("../src"))

import planmpc  # noqa: E402

project = "planmpc"
author = "János Abonyi"
copyright = f"{date.today().year}, {author}"
release = version = planmpc.__version__

extensions = ["sphinx.ext.autodoc", "sphinx.ext.autosummary", "sphinx.ext.mathjax", "sphinx.ext.viewcode", "numpydoc",
              "sphinx_gallery.gen_gallery", "sphinx_copybutton", "sphinx_design"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
autosummary_generate = True
autodoc_typehints = "none"
numpydoc_show_class_members = False

sphinx_gallery_conf = {
    "examples_dirs": "../examples",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/plot_",
    "within_subsection_order": "FileNameSortKey",
    "download_all_examples": False,
    "image_scrapers": ("matplotlib",),
    "capture_repr": ("_repr_html_", "__repr__"),
    "first_notebook_cell": "%pip install -q git+https://github.com/ComplexSystemsIntelligence/training-plan-mpc",
    "default_thumb_file": os.path.join(os.path.dirname(__file__), "_static", "logo.png"),
    "show_memory": False,
}

html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_js_files = ["new-tab.js",
                 ("https://gc.zgo.at/count.js",
                  {"async": "async", "data-goatcounter": "https://complexsystemsintelligence.goatcounter.com/count"})]
html_logo = "_static/logo.png"
html_favicon = "_static/favicon.png"
html_title = "planmpc"
html_theme_options = {
    "github_url": "https://github.com/ComplexSystemsIntelligence/training-plan-mpc",
    "logo": {"text": "planmpc"},
    "external_links": [{"name": "Complex Systems Intelligence", "url": "https://complexsystemsintelligence.github.io/"}],
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version"],
}
