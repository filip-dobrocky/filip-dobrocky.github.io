import re
import json
import inspect
from pathlib import Path
from md2pdf.core import md2pdf

# Paths
input_md = "../content/cv/index.md"
achievements_json = "../data/achievements.json"
LONG_MARKER = "<!-- long-cv -->"
css_path = "cv-pdf-style.css"  # Adjust as needed


def load_svg(path):
    with open(path, "r", encoding="utf-8") as f:
        svg = f.read().replace('\n', '').replace('"', "'")
    # Insert width and height attributes into the <svg> tag
    svg = re.sub(r'<svg([^>]*)>', r'<svg\1 width="1em" height="1em" style="vertical-align:middle; margin-right:0.3em;">', svg)
    return svg

house_svg = load_svg("fontawesome-free-7.0.0-web/svgs/solid/house.svg")
phone_svg = load_svg("fontawesome-free-7.0.0-web/svgs/solid/phone.svg")
envelope_svg = load_svg("fontawesome-free-7.0.0-web/svgs/solid/envelope.svg")
globe_svg = load_svg("fontawesome-free-7.0.0-web/svgs/solid/globe.svg")

linkedin_svg = load_svg("fontawesome-free-7.0.0-web/svgs-full/brands/linkedin.svg")
github_svg = load_svg("fontawesome-free-7.0.0-web/svgs-full/brands/github.svg")
bandcamp_svg = load_svg("fontawesome-free-7.0.0-web/svgs-full/brands/bandcamp.svg")

header = f"""
<div class='header'>
    <span class='name-row'>
        <span class='title'>Ing.</span>
        <span class='name'>Filip Dobrocký</span>
        <span class='links'>
            <a href="https://github.com/filip-dobrocky">{github_svg}</a>
            <a href="https://www.linkedin.com/in/filip-dobrocky">{linkedin_svg}</a>
            <a href="https://filipdobrocky.bandcamp.com">{bandcamp_svg}</a>
        </span>
    </span>
    <span class='location'>
        {house_svg} Brno, CZ
    </span>
    <div class='contact-row'>
        <span>
            {phone_svg} <a href="tel:+420705915336">+420 705 915 336</a>
        </span>
        <span>
            {envelope_svg} <a href="mailto:filip.dobrocky@gmail.com">filip.dobrocky@gmail.com</a>
        </span>
        <span>
            {globe_svg} <a href="https://filip-dobrocky.github.io">filip-dobrocky.github.io</a>
        </span>
    </div>
</div>
"""

def presentations_markdown(path):
    with open(path, "r", encoding="utf-8") as f:
        items = json.load(f)["list"]
    rows = []
    for a in sorted((a for a in items if a.get("selected")), key=lambda a: a["date"], reverse=True):
        detail = f"**{a['title']}** · {a['type']}  \n{a['place']}"
        if a.get("description"):
            detail += f" · {a['description']}"
        rows.append(f"{{{{< columns>}}}}\n{a['date'][:4]}\n{{{{< column>}}}}\n{detail}\n{{{{< endcolumns>}}}}")
    return "\n".join(rows)


def preprocess_markdown(input_path, output_path, long):

    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Remove Hugo front matter
    content = re.sub(r"^---.*?---\s*", "", content, flags=re.DOTALL)

    # Extract content after '# CV'
    match = re.search(r"# CV(.*)", content, flags=re.DOTALL)
    cv_content = match.group(1) if match else content

    # Short CV ends at the marker; the long one keeps the rest, with presentations from achievements.json
    if long:
        cv_content = re.sub(r"\{\{< achievements[^>]*>\}\}", lambda _: presentations_markdown(achievements_json), cv_content)
    else:
        cv_content = cv_content.split(LONG_MARKER)[0]

    # Replace Hugo shortcodes with HTML tags
    cv_content = cv_content.replace("{{< columns>}}", "<span class=\"cv-row\">\n<span class=\"cv-year\">")
    cv_content = cv_content.replace("{{< column>}}", "</span>\n<span class=\"cv-detail\">")
    cv_content = cv_content.replace("{{< endcolumns>}}", "</span>\n</span>")

    final_content = header + cv_content.strip()

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_content)

def generate_pdf(md_path, pdf_path, css_path):
    # Support both old and new md2pdf signatures
    params = inspect.signature(md2pdf).parameters
    kwargs = {}

    if "md" in params:
        kwargs["md"] = Path(md_path)
    elif "md_file_path" in params:
        kwargs["md_file_path"] = md_path

    if "css" in params:
        kwargs["css"] = Path(css_path)
    elif "css_file_path" in params:
        kwargs["css_file_path"] = css_path

    output = Path(pdf_path) if "md" in params else pdf_path
    md2pdf(output, **kwargs)

if __name__ == "__main__":
    for name, long in (("cv", False), ("cv_long", True)):
        preprocess_markdown(input_md, f"{name}_preprocessed.md", long)
        generate_pdf(f"{name}_preprocessed.md", f"{name}.pdf", css_path)
        print(f"PDF generated at {name}.pdf")