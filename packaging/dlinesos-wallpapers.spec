Name:           dlinesos-wallpapers
Version:        1.0
Release:        %{release_number}%{?dist}
Summary:        Official wallpapers for D-LinesOS-XD
License:        GPL-3.0-only
BuildArch:      noarch
Source0:        %{name}-%{version}.tar.gz
BuildRequires:  python3
Obsoletes:      dlinesos-wallpapers-cosmic < %{version}-%{release}

%description
The official wallpaper collection for D-LinesOS-XD.

%prep
%setup -q -n %{name}-%{version}

%build

%install
mkdir -p %{buildroot}%{_datadir}/backgrounds/dlinesos
cp -a src-wallpapers/. %{buildroot}%{_datadir}/backgrounds/dlinesos/
for wallpaper in %{buildroot}%{_datadir}/backgrounds/dlinesos/*.heic; do
  [ -f "$wallpaper" ] || continue
  mv "$wallpaper" "${wallpaper%.heic}.heif"
done
python3 scripts/install_desktop_integrations.py \
  --wallpaper-dir %{buildroot}%{_datadir}/backgrounds/dlinesos \
  --install-path %{_datadir}/backgrounds/dlinesos \
  --kde-root %{buildroot}%{_datadir}/wallpapers \
  --desktop-data-root %{buildroot}%{_datadir}

%files
%license LICENSE
%{_datadir}/backgrounds/dlinesos/
%{_datadir}/wallpapers/dlinesos-*/
%{_datadir}/gnome-background-properties/dlinesos-wallpapers.xml
%{_datadir}/cinnamon-background-properties/wallpapers-dlinesos.xml
%{_datadir}/mate-background-properties/dlinesos-wallpapers.xml
