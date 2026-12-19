#!/bin/sh
set -eu

script_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
source_dir="$script_dir/../src-wallpapers"
destination=${1:-/usr/share/backgrounds/dlinesos}

if [ ! -d "$source_dir" ]; then
    printf 'Wallpaper files were not found relative to this script.\n' >&2
    exit 1
fi

install -d "$destination"
cp -a "$source_dir/." "$destination/"
for wallpaper in "$destination"/*.heic; do
    [ -f "$wallpaper" ] || continue
    mv "$wallpaper" "${wallpaper%.heic}.heif"
done

legacy_metadata="$destination/metadata.desktop"
if [ -f "$legacy_metadata" ]; then
    if tr -d '\r' < "$legacy_metadata" | grep -Fqx 'Name=D-LinesOS Wallpapers' &&
        tr -d '\r' < "$legacy_metadata" | grep -Fqx 'X-KDE-PluginInfo-Name=dlinesos'; then
        rm "$legacy_metadata"
    else
        printf 'Cannot register KDE wallpapers: unexpected metadata file at %s\n' "$legacy_metadata" >&2
        exit 1
    fi
fi

legacy_catalog="$destination/catalog.json"
if [ -f "$legacy_catalog" ] &&
    grep -Fqx '  "schema_version": 1,' "$legacy_catalog" &&
    grep -Fqx '  "images": [' "$legacy_catalog"; then
    rm "$legacy_catalog"
fi

legacy_package_root="/usr/share/wallpapers/dlinesos-kde"
if [ -d "$legacy_package_root" ] && [ ! -L "$legacy_package_root" ]; then
    for package_dir in "$legacy_package_root"/dlinesos-*; do
        [ -d "$package_dir" ] && [ ! -L "$package_dir" ] || continue
        package_name=${package_dir##*/}
        package_metadata="$package_dir/metadata.json"
        if [ -f "$package_metadata" ] &&
            grep -Fqx '  "KPackageStructure": "Wallpaper/Images",' "$package_metadata" &&
            grep -Fqx "    \"Id\": \"$package_name\"," "$package_metadata"; then
            rm -r "$package_dir"
        fi
    done
fi
rmdir "$legacy_package_root" 2>/dev/null || :

if [ "$destination" = /usr/share/backgrounds/dlinesos ]; then
    python3 "$script_dir/install_desktop_integrations.py" \
        --wallpaper-dir "$destination" \
        --install-path "$destination" \
        --kde-root /usr/share/wallpapers \
        --desktop-data-root /usr/share
fi
printf 'Installed wallpapers to %s\n' "$destination"
