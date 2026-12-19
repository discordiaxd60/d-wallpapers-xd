Name:           dlinesos-wallpapers
Version:        1.0
Release:        %{release_number}%{?dist}
Summary:        Official wallpapers for D-LinesOS-XD
License:        GPL-3.0-only
BuildArch:      noarch
Source0:        %{name}-%{version}.tar.gz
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
mkdir -p %{buildroot}%{_datadir}/wallpapers
ln -s ../backgrounds/dlinesos %{buildroot}%{_datadir}/wallpapers/dlinesos

%files
%license LICENSE
%{_datadir}/backgrounds/dlinesos/
%{_datadir}/wallpapers/dlinesos
