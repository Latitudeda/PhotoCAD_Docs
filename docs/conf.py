# Configuration file for the Sphinx documentation builder.

# -- Project information

project = "PhotoCAD"
copyright = "2024, Latitudeda.com"
author = "latitudeda.com"

release = "1.7"
version = "1.7.0"


# -- General configuration

extensions = [
    "multiproject",
    "sphinx.ext.duration",
    "sphinx.ext.doctest",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx.ext.mathjax",
    "sphinx_design",
]

multiproject_projects = {
    "en": {
        "use_config_file": False,
        "config": {
            "project": "PhotoCAD",
            "copyright": "2024, Latitudeds.com",
            "author": "latitudeds.com",
        },
    },
    "zh": {
        "use_config_file": False,
        "config": {
            "project": "PhotoCAD",
            "copyright": "2024, Latitudeda.com",
            "author": "latitudeda.com",
        },
    },
}

intersphinx_mapping = {
    "python": ("https://docs.python.org/3/", None),
    "sphinx": ("https://www.sphinx-doc.org/en/master/", None),
}
intersphinx_disabled_domains = ["std"]

templates_path = ["_templates"]
html_js_files = [
    "https://ajax.aspnetcdn.com/ajax/jQuery/jquery-3.6.2.min.js",
]

# -- Options for HTML output

html_theme = "sphinx_rtd_theme"

# -- Options for EPUB output
epub_show_urls = "footnote"

html_theme_options = {
    "navigation_depth": 5,
    "collapse_navigation": False,
}

# current_project = get_project(multiproject_projects)

# if current_project == "en":
#     language = "en"
# elif current_project == "dev":
#     language = "es"

# Keep scaled images on the current page even when JavaScript is unavailable.
html_static_path = ["_static"]


# Section roots under the 2P0 toctree in en/index.rst.
PREVIEW_SECTIONS = (
    "01_Installation/", "02_QuickStart/", "03_components/", "04_Circuit/",
    "06_GPDK/", "09_api/", "10_awg/",
)


def mark_preview_images(app, doctree, docname):
    from docutils import nodes

    if docname.startswith(PREVIEW_SECTIONS):
        for image in doctree.findall(nodes.image):
            if not isinstance(image.parent, nodes.reference):
                for name in ("no-scaled-link", "preview-image"):
                    if name not in image["classes"]:
                        image["classes"].append(name)


def setup(app):
    app.connect("doctree-resolved", mark_preview_images)
    app.add_js_file("image-preview.js", defer="defer")
    app.add_css_file("image-preview.css")
