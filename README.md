# D-LinesOS-XD Wallpapers

The official wallpaper collection for **D-LinesOS-XD**. Browse the images in [`src-wallpapers`](src-wallpapers) and enjoy them on your desktop.

## Primary platform: Fedora with COSMIC

Add the Fedora repository:

```sh
sudo tee /etc/yum.repos.d/dlinesos-wallpapers.repo >/dev/null <<'EOF'
[dlinesos-wallpapers]
name=D-LinesOS-XD Wallpapers
baseurl=https://discordiaxd60.github.io/d-wallpapers-xd/fedora/
enabled=1
gpgcheck=0
repo_gpgcheck=0
EOF
```

Install the COSMIC package:

```sh
sudo dnf install dlinesos-wallpapers-cosmic
```

The package installs images together under `/usr/share/backgrounds/dlinesos`, which COSMIC includes in its wallpaper browser. The COSMIC package also exposes the HEIC wallpaper with a `.heif` extension so it appears in COSMIC's image picker.

To receive future collection updates:

```sh
sudo dnf upgrade dlinesos-wallpapers-cosmic
```

> **Note:** Fedora RPMs and repository metadata are currently unsigned. Only add this repository if you trust this project.

## Install on Debian or Ubuntu with APT

Add the repository to your APT sources:

```sh
echo "deb [trusted=yes] https://discordiaxd60.github.io/d-wallpapers-xd/ ./" \
  | sudo tee /etc/apt/sources.list.d/dlinesos-wallpapers.list
```

Then install the wallpaper collection:

```sh
sudo apt update
sudo apt install dlinesos-wallpapers
```

The images are installed under `/usr/share/wallpapers/dlinesos`. To receive future collection updates:

```sh
sudo apt update
sudo apt upgrade
```

> **Note:** This APT repository currently uses unsigned packages. Only add it if you trust this project.

## Other Linux distributions

These installation options are **Untested yet**.

### Arch Linux and Manjaro (Untested yet)

Install the build tools, clone the repository, and build the package locally:

```sh
sudo pacman -S --needed base-devel git
git clone https://github.com/discordiaxd60/d-wallpapers-xd.git
cd d-wallpapers-xd/packaging/arch
makepkg -si
```

### openSUSE (Untested yet)

Use the Fedora RPM repository with Zypper. Its metadata and RPMs are unsigned, and this command disables GPG checks; only use it if you trust this project. The general-purpose package installs wallpapers under `/usr/share/wallpapers/dlinesos`:

```sh
sudo zypper addrepo --refresh --no-gpgcheck \
  https://discordiaxd60.github.io/d-wallpapers-xd/fedora/ dlinesos-wallpapers
sudo zypper refresh
sudo zypper install dlinesos-wallpapers
```

On COSMIC, select `/usr/share/wallpapers/dlinesos` in the folder picker to view these images.

### Other distributions (Untested yet)

Clone the repository and use the distro-neutral installer:

```sh
git clone https://github.com/discordiaxd60/d-wallpapers-xd.git
cd d-wallpapers-xd
sudo sh scripts/install-wallpapers.sh
```

For COSMIC, install into its system wallpaper directory instead:

```sh
sudo sh scripts/install-wallpapers.sh /usr/share/backgrounds/dlinesos
```

To install just for your user, pass a destination under your home directory instead:

```sh
sh scripts/install-wallpapers.sh "$HOME/.local/share/wallpapers/dlinesos"
```

The images are plain files and can be selected from your desktop environment's wallpaper settings. User-local and custom-destination installs should be selected manually.

## Wallpaper collection

New wallpapers are published through the APT and Fedora repositories as the collection grows.

Please enjoy these wallpapers for personal use, but do not republish them elsewhere.
