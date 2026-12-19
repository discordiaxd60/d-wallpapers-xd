#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape


IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".heif", ".heic"}


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def package_id(filename):
    stem = Path(filename).stem
    slug = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-") or "wallpaper"
    suffix = hashlib.sha256(filename.encode("utf-8")).hexdigest()[:8]
    return f"dlinesos-{slug}-{suffix}"


def display_name(filename):
    return re.sub(r"\s+", " ", Path(filename).stem.replace("_", " ")).strip()


def package_metadata(filename, identifier):
    return {
        "KPackageStructure": "Wallpaper/Images",
        "KPlugin": {
            "Id": identifier,
            "Name": display_name(filename),
        },
    }


def desktop_metadata(filename, identifier):
    return (
        "[Desktop Entry]\n"
        f"Name={display_name(filename)}\n"
        f"X-KDE-PluginInfo-Name={identifier}\n"
    )


def wallpaper_catalog(images, install_path):
    entries = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>", "<wallpapers>"]
    for image in images:
        filename = image.name
        path = escape(str(install_path / filename))
        name = escape(display_name(filename))
        entries.extend(
            [
                "  <wallpaper deleted=\"false\">",
                f"    <name>{name}</name>",
                f"    <filename>{path}</filename>",
                "    <options>zoom</options>",
                "    <shade_type>solid</shade_type>",
                "    <pcolor>#000000</pcolor>",
                "    <scolor>#000000</scolor>",
                "  </wallpaper>",
            ]
        )
    entries.append("</wallpapers>")
    return "\n".join(entries) + "\n"


def generated_package(package_dir, wallpaper_dir):
    if not package_dir.is_dir() or package_dir.is_symlink():
        return False
    try:
        metadata = json.loads((package_dir / "metadata.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False

    plugin = metadata.get("KPlugin") if isinstance(metadata, dict) else None
    if (
        not isinstance(metadata, dict)
        or metadata.get("KPackageStructure") != "Wallpaper/Images"
        or not isinstance(plugin, dict)
        or plugin.get("Id") != package_dir.name
        or not package_dir.name.startswith("dlinesos-")
    ):
        return False

    image_dir = package_dir / "contents" / "images"
    links = list(image_dir.iterdir()) if image_dir.is_dir() else []
    roots = {
        wallpaper_dir.resolve(),
        (package_dir.parent / "dlinesos").resolve(),
    }
    return bool(links) and all(
        link.is_symlink()
        and link.resolve(strict=False).parent in roots
        and link.suffix.lower() in IMAGE_SUFFIXES
        for link in links
    )


def install_kde_package(image, package_root, wallpaper_dir):
    identifier = package_id(image.name)
    package_dir = package_root / identifier
    if package_dir.is_symlink() or (
        package_dir.exists() and not generated_package(package_dir, wallpaper_dir)
    ):
        fail(f"Refusing to overwrite an unrelated KDE wallpaper package: {package_dir}")

    image_dir = package_dir / "contents" / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    image_link = image_dir / image.name
    relative_image = os.path.relpath(image, image_dir)
    if image_link.is_symlink():
        if image_link.resolve(strict=False) != image.resolve():
            image_link.unlink()
            image_link.symlink_to(relative_image)
    elif image_link.exists():
        fail(f"Refusing to replace an existing KDE package image: {image_link}")
    else:
        image_link.symlink_to(relative_image)

    (package_dir / "metadata.json").write_text(
        json.dumps(package_metadata(image.name, identifier), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (package_dir / "metadata.desktop").write_text(
        desktop_metadata(image.name, identifier),
        encoding="utf-8",
    )


def validate_kde_package(image, package_root):
    identifier = package_id(image.name)
    package_dir = package_root / identifier
    try:
        metadata = json.loads((package_dir / "metadata.json").read_text(encoding="utf-8"))
        desktop = (package_dir / "metadata.desktop").read_text(encoding="utf-8")
        image_link = package_dir / "contents" / "images" / image.name
        link_valid = image_link.is_symlink() and image_link.resolve(strict=True) == image.resolve(strict=True)
    except (OSError, json.JSONDecodeError) as error:
        fail(f"KDE package for {image.name} is incomplete: {error}")
    if metadata != package_metadata(image.name, identifier):
        fail(f"KDE package metadata does not match {image.name}.")
    if desktop != desktop_metadata(image.name, identifier):
        fail(f"KDE desktop metadata does not match {image.name}.")
    if not link_valid:
        fail(f"KDE package image link is missing or incorrect: {image_link}")


def main():
    parser = argparse.ArgumentParser(
        description="Install or verify minimal KDE and GNOME-family wallpaper picker integration."
    )
    parser.add_argument("--wallpaper-dir", required=True, type=Path)
    parser.add_argument("--kde-root", required=True, type=Path)
    parser.add_argument("--desktop-data-root", required=True, type=Path)
    parser.add_argument("--install-path", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    wallpaper_dir = args.wallpaper_dir.resolve()
    kde_root = args.kde_root.resolve()
    desktop_root = args.desktop_data_root.resolve()
    install_path = args.install_path or wallpaper_dir
    if not wallpaper_dir.is_dir():
        fail(f"Wallpaper directory does not exist: {wallpaper_dir}")
    images = sorted(
        (path for path in wallpaper_dir.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES),
        key=lambda path: path.name.casefold(),
    )
    if not images:
        fail(f"No supported wallpaper images found in {wallpaper_dir}.")

    for image in images:
        if not image.is_file():
            fail(f"Wallpaper image is missing: {image}")

    expected_ids = {package_id(image.name) for image in images}
    if not args.check:
        kde_root.mkdir(parents=True, exist_ok=True)
        for image in images:
            install_kde_package(image, kde_root, wallpaper_dir)
        for package_dir in kde_root.glob("dlinesos-*"):
            if package_dir.name not in expected_ids and generated_package(package_dir, wallpaper_dir):
                shutil.rmtree(package_dir)

    catalog = wallpaper_catalog(images, install_path)
    catalog_paths = (
        desktop_root / "gnome-background-properties" / "dlinesos-wallpapers.xml",
        desktop_root / "cinnamon-background-properties" / "wallpapers-dlinesos.xml",
        desktop_root / "mate-background-properties" / "dlinesos-wallpapers.xml",
    )
    for catalog_path in catalog_paths:
        if args.check:
            try:
                actual_catalog = catalog_path.read_text(encoding="utf-8")
            except OSError as error:
                fail(f"Cannot read desktop wallpaper catalog {catalog_path}: {error}")
            if actual_catalog != catalog:
                fail(f"Desktop wallpaper catalog is out of date: {catalog_path}")
        else:
            catalog_path.parent.mkdir(parents=True, exist_ok=True)
            catalog_path.write_text(catalog, encoding="utf-8")

    if args.check:
        for image in images:
            validate_kde_package(image, kde_root)

    action = "Validated" if args.check else "Installed"
    print(f"{action} desktop integration for {len(images)} wallpapers.")


if __name__ == "__main__":
    main()
