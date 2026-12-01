Name:           dlinesos-wallpapers-cosmic
Version:        1.0
Release:        %{release_number}%{?dist}
Summary:        D-LinesOS-XD wallpapers for COSMIC Desktop
License:        GPL-3.0-only
BuildArch:      noarch
Source0:        dlinesos-wallpapers-1.0.tar.gz

%description
The official wallpaper collection for D-LinesOS-XD, packaged for COSMIC Desktop.

%prep
%setup -q -n dlinesos-wallpapers-1.0

%build

%install
mkdir -p %{buildroot}%{_datadir}/backgrounds/dlinesos
cp -a src-wallpapers/. %{buildroot}%{_datadir}/backgrounds/dlinesos/
for wallpaper in %{buildroot}%{_datadir}/backgrounds/dlinesos/*.heic; do
  [ -f "$wallpaper" ] || continue
  mv "$wallpaper" "${wallpaper%.heic}.heif"
done

%files
%license LICENSE
%{_datadir}/backgrounds/dlinesos/
