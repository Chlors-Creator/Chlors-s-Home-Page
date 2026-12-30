"""Build the Nginx archive from an Astro dist directory, preserving UTF-8 paths."""
import argparse
import html
import io
import re
import tarfile
from pathlib import Path

PAGES = "https://chlors-s-home-page.pages.dev"
CONSOLE_LINK = re.compile(r'href="/console/"(?: data-astro-prefetch="viewport")?')
ICP = re.compile(r"[\u4e00-\u9fff]+ICP[备证][0-9]+号(?:-[0-9]+)?[A-Za-z]?", re.I)


def render_page(source, icp):
    page = CONSOLE_LINK.sub(f'href="{PAGES}/console/" data-astro-reload', source)
    if not icp:
        return page
    footer = (
        '<footer style="text-align:center;padding:1em">'
        '<a rel="noopener" target="_blank" href="https://beian.miit.gov.cn/">'
        f'{html.escape(icp)}</a></footer>'
    )
    if "</main>" not in page:
        raise ValueError("Missing </main> in homepage")
    return page.replace("</main>", footer + "</main>", 1)


def add_file(archive, path, icp):
    name = path.relative_to("dist").as_posix()
    if path.is_symlink():
        raise ValueError(f"Unexpected symbolic link: {name}")
    if not path.is_file() or name.startswith("console/") or path.name in {"_headers", ".gitkeep"}:
        return
    if path.suffix != ".html":
        archive.add(path, arcname=name, recursive=False)
        return
    content = render_page(path.read_text(encoding="utf-8"), icp if name == "index.html" else None)
    payload = content.encode("utf-8")
    entry = archive.gettarinfo(str(path), arcname=name)
    entry.size = len(payload)
    archive.addfile(entry, io.BytesIO(payload))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preview", action="store_true")
    mode.add_argument("--icp", help="Approved website ICP number")
    args = parser.parse_args()
    if not args.preview and not ICP.fullmatch(args.icp):
        parser.error("Enter the complete approved ICP number")
    if not Path("dist/index.html").is_file() or args.output.resolve().is_relative_to(Path("dist").resolve()):
        parser.error("Run after building the site, with the archive outside dist")
    with tarfile.open(args.output, "x", encoding="utf-8") as archive:
        for path in sorted(Path("dist").rglob("*")):
            add_file(archive, path, args.icp)


if __name__ == "__main__":
    main()
