%global debug_package %{nil}
%global _build_id_links none
%global __os_install_post %{nil}

Name:           openchamber
Version:        2.12.1
Release:        1%{?dist}
Summary:        Workspace for AI coding agents

License:        MIT AND BSD-3-Clause AND LGPL-2.1-or-later
URL:            https://openchamber.dev

# Official upstream Linux build (MIT sources at
# https://github.com/openchamber/openchamber). The release RPM bundles
# Electron/Chromium; their license texts are installed under /opt/OpenChamber.
Source0:        https://github.com/openchamber/openchamber/releases/download/v%{version}/OpenChamber-%{version}-linux-x86_64.rpm
Source1:        LICENSE

ExclusiveArch:  x86_64

# Binary repack of the official RPM. All application files live under
# /opt/OpenChamber and ship Electron's bundled libraries; automatic provides
# would for example claim libvulkan.so.1. Requirements mirror the official
# package instead.
AutoReqProv:    no
Requires:       at-spi2-core
Requires:       gtk3
Requires:       libXtst
Requires:       libuuid
Requires:       libXScrnSaver
Requires:       libnotify
Requires:       nss
Requires:       xdg-utils
Requires(post): util-linux

BuildRequires:  cpio
BuildRequires:  desktop-file-utils

# Fedora package names are lowercase. Replace the official OpenChamber package
# (capitalised name from electron-builder) when it is installed so dnf can
# switch over cleanly.
Provides:       OpenChamber = %{version}-%{release}
Obsoletes:      OpenChamber <= %{version}-%{release}

%description
OpenChamber is an open-source workspace for AI coding agents: work with one
agent or coordinate many, choose models, run on your own machines and pick up
sessions from a browser or phone.

This package repackages the official OpenChamber Linux x86_64 RPM published on
GitHub. The application files are unchanged; the bundled package-type marker
keeps the built-in updater disabled for RPM installs, so updates come from
this repository through dnf. OpenChamber's source code is MIT licensed at
https://github.com/openchamber/openchamber.

%prep
# The only source is a binary RPM, unpacked in %%install.

%build
# Nothing to compile; the upstream RPM already contains the Electron build.

%install
install -d %{buildroot}
cd %{buildroot}
rpm2cpio %{SOURCE0} | cpio -idmu --quiet

# Upstream's payload carries build-id symlinks from its own build; they are
# not needed at runtime and must not collide with Fedora's build-id links.
rm -rf %{buildroot}/usr/lib/.build-id

# Run without setuid when unprivileged user namespaces are available (the
# normal case on Fedora). %%post adjusts this for kernels without them.
chmod 0755 %{buildroot}/opt/OpenChamber/chrome-sandbox

install -d %{buildroot}%{_licensedir}/%{name}
install -pm 0644 %{SOURCE1} %{buildroot}%{_licensedir}/%{name}/LICENSE

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/openchamber.desktop

%post
stop_server_services() {
  for exe_link in /proc/[0-9]*/exe; do
    pid=${exe_link#/proc/}
    pid=${pid%/exe}
    target=$(readlink "$exe_link" 2>/dev/null) || continue
    case "$target" in
      '/opt/OpenChamber/'*) ;;
      *) continue ;;
    esac
    if tr '\0' '\n' < "/proc/$pid/cmdline" 2>/dev/null | grep -qx -e 'OpenChamber Server' -e '--title=OpenChamber Server'; then
      kill -TERM "$pid" 2>/dev/null || true
    fi
  done
}
stop_server_services

if [ ! -L /proc/self/ns/user ] || ! unshare --user true 2>/dev/null; then
    chmod 4755 /opt/OpenChamber/chrome-sandbox 2>/dev/null || :
else
    chmod 0755 /opt/OpenChamber/chrome-sandbox 2>/dev/null || :
fi

%postun
if [ "$1" -eq 0 ]; then
  for exe_link in /proc/[0-9]*/exe; do
    pid=${exe_link#/proc/}
    pid=${pid%/exe}
    target=$(readlink "$exe_link" 2>/dev/null) || continue
    case "$target" in
      '/opt/OpenChamber/'*) ;;
      *) continue ;;
    esac
    if tr '\0' '\n' < "/proc/$pid/cmdline" 2>/dev/null | grep -qx -e 'OpenChamber Server' -e '--title=OpenChamber Server'; then
      kill -TERM "$pid" 2>/dev/null || true
    fi
  done
fi

%files
%license %{_licensedir}/%{name}/LICENSE
/opt/OpenChamber
/usr/share/applications/openchamber.desktop
/usr/share/icons/hicolor/512x512/apps/openchamber.png

%changelog
* Sun Dec 27 2026 Benedikt Nimmervoll <beneedict@users.noreply.github.com> - 2.12.1-1
- Update to OpenChamber 2.12.1.
* Fri Dec 25 2026 Benedikt Nimmervoll <beneedict@users.noreply.github.com> - 2.12.0-1
- Initial COPR package: repack of the official OpenChamber 2.12.0 x86_64 RPM
  with Fedora metadata and package-managed updates through dnf.
