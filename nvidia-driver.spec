%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_ldconfig %{nil}
%define _build_id_links none

# systemd 248+
%if 0%{?rhel} == 8
%global _systemd_util_dir %{_prefix}/lib/systemd
%endif

Name:           nvidia-driver
Version:        620.85.02
Release:        1%{?dist}
Summary:        NVIDIA's proprietary display driver for NVIDIA graphic cards
Epoch:          3
License:        NVIDIA License
URL:            http://www.nvidia.com/object/unix.html
ExclusiveArch:  %{ix86} x86_64 aarch64

Source0:        %{name}-%{version}-i386.tar.xz
Source1:        %{name}-%{version}-x86_64.tar.xz
Source2:        %{name}-%{version}-aarch64.tar.xz
Source7:        nvidia-powerd.service
Source8:        60-nvidia-powerd.rules
Source13:       alternate-install-present

Source40:       com.nvidia.driver.metainfo.xml
Source41:       parse-supported-gpus.py
Source42:       com.nvidia.driver.png

Source99:       nvidia-generate-tarballs.sh

%ifarch x86_64 aarch64
BuildRequires:  libappstream-glib
%if 0%{?rhel} == 8
# xml.etree.ElementTree has indent only from 3.9+:
BuildRequires:  python(abi) >= 3.9
%else
BuildRequires:  python3
%endif
BuildRequires:  systemd-rpm-macros
%endif

Requires:       nvidia-driver-libs%{?_isa} = %{?epoch:%{epoch}:}%{version}
Requires:       nvidia-kmod-common = %{?epoch:%{epoch}:}%{version}

Conflicts:      nvidia-x11-drv
Conflicts:      xorg-x11-drv-nvidia

%description
This package provides the most recent NVIDIA display driver which allows for
hardware accelerated rendering with recent NVIDIA chipsets.

For the full product support list, please consult the release notes for driver
version %{version}.

%package libs
Summary:        Libraries for %{name}
Requires:       egl-gbm%{?_isa} >= 2:1.1.3
Requires:       egl-wayland2%{?_isa} >= 1.0.0
Requires:       egl-x11%{?_isa} >= 1.0.4
Requires:       libvdpau%{?_isa} >= 1.5
Requires:       libglvnd%{?_isa} >= 1.0
Requires:       libglvnd-egl%{?_isa} >= 1.0
Requires:       libglvnd-gles%{?_isa} >= 1.0
Requires:       libglvnd-glx%{?_isa} >= 1.0
Requires:       libglvnd-opengl%{?_isa} >= 1.0
Requires:       vulkan-loader
# dlopened: libnvidia-gpucomp, libnvidia-ml
Requires:       %{name}-common%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

Conflicts:      nvidia-x11-drv-libs
Conflicts:      xorg-x11-drv-nvidia-libs

# Already provides VK_EXT_swapchain_colorspace and VK_EXT_hdr_metadata
Obsoletes:      VK_hdr_layer < 1

%description libs
This package provides the shared libraries for %{name}.

%package cuda-libs
Summary:        Libraries for %{name}-cuda
# dlopened: libnvidia-cfg, libnvidia-gpucomp, libnvidia-ml
Requires:       %{name}-common%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

Conflicts:      xorg-x11-drv-nvidia-cuda-libs

%description cuda-libs
This package provides the CUDA libraries for %{name}-cuda.

%package -n libnvidia-fbc
Summary:        NVIDIA OpenGL-based Framebuffer Capture libraries
Provides:       nvidia-driver-NvFBCOpenGL = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      nvidia-driver-NvFBCOpenGL < %{?epoch:%{epoch}:}%{version}-%{release}
# dlopened (libnvidia-encode.so):
Requires:       %{name}-cuda-libs%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description -n libnvidia-fbc
This library provides a high performance, low latency interface to capture and
optionally encode the composited framebuffer of an X screen. NvFBC are private
APIs that are only available to NVIDIA approved partners for use in remote
graphics scenarios.

%package common
Summary:        Common files and tools for NVIDIA driver
Obsoletes:      libnvidia-cfg < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      libnvidia-gpucomp < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      libnvidia-ml < %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       cuda-nvml%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libnvidia-cfg = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libnvidia-gpucomp = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libnvidia-ml = %{?epoch:%{epoch}:}%{version}-%{release}

%description common
This package contains various libraries and tools which are used by other driver
components in both desktop and compute only scenarios.

%ifarch x86_64 aarch64

%package cuda
Summary:        CUDA integration for %{name}
Requires:       %{name}-cuda-libs%{?_isa} = %{?epoch:%{epoch}:}%{version}
Requires:       nvidia-kmod-common = %{?epoch:%{epoch}:}%{version}
Requires:       nvidia-persistenced = %{?epoch:%{epoch}:}%{version}
Requires:       (ocl-icd or OpenCL-ICD-Loader)
Requires:       opencl-filesystem

Conflicts:      xorg-x11-drv-nvidia-cuda

%description cuda
This package provides the CUDA integration components for %{name}.

%if 0%{?fedora} || 0%{?rhel} < 10
%package -n xorg-x11-nvidia
Summary:        X.org X11 NVIDIA driver and extensions
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}
Requires:       xorg-x11-server-Xorg%{?_isa}
Supplements:    (nvidia-driver and xorg-x11-server-Xorg)

Conflicts:      xorg-x11-drv-nvidia

%description -n xorg-x11-nvidia
The NVIDIA X.org X11 driver and associated components.
%endif

%package -n libnvidia-fmdrv
Summary:        Fabric Manager API versioning and compatibility layer

%description -n libnvidia-fmdrv
Fabric Manager API versioning and compatibility layer.

%package -n libnvidia-imex
Summary:        IMEX API versioning and a compatibility layer.

%description -n libnvidia-imex
IMEX API versioning and a compatibility layer

%endif
 
%prep
%ifarch %{ix86}
%setup -q -n %{name}-%{version}-i386
%endif

%ifarch x86_64
%setup -q -T -b 1 -n %{name}-%{version}-x86_64
%endif

%ifarch aarch64
%setup -q -T -b 2 -n %{name}-%{version}-aarch64
%endif

%ifarch x86_64
%if 0%{?rhel} == 8
rm -f libnvidia-pkcs11-openssl3.so.%{version}
%else
rm -f libnvidia-pkcs11.so.%{version}
%endif
%endif

# Avoid harmless Vulkan loader message:
# WARNING: [Loader Message] Code 0 : Path to given binary /usr/lib64/libGLX_nvidia.so.590.48.01
# was found to differ from OS loaded path /usr/lib64/libGLX_nvidia.so.0
# See also https://github.com/negativo17/nvidia-driver/issues/195
mv libGLX_nvidia.so.%{version} libGLX_nvidia.so.0
ln -sf libGLX_nvidia.so.0 libGLX_nvidia.so.%{version}

# Create symlinks for shared objects
ldconfig -vn .

# Required for building gstreamer 1.0 NVENC plugins
ln -sf libnvidia-encode.so.%{version} libnvidia-encode.so

# Required for building ffmpeg 3.1 Nvidia CUVID
ln -sf libnvcuvid.so.%{version} libnvcuvid.so

# Required for building against CUDA
ln -sf libcuda.so.%{version} libcuda.so

%build

%install
# EGL loader
install -p -m 0644 -D 10_nvidia.json %{buildroot}%{_datadir}/glvnd/egl_vendor.d/10_nvidia.json

# Vulkan loader
install -p -m 0644 -D nvidia_icd.json %{buildroot}%{_datadir}/vulkan/icd.d/nvidia_icd.%{_target_cpu}.json
sed -i -e 's|libGLX_nvidia|%{_libdir}/libGLX_nvidia|g' %{buildroot}%{_datadir}/vulkan/icd.d/nvidia_icd.%{_target_cpu}.json

%ifarch x86_64 aarch64
# Vulkan SC loader and compiler
install -p -m 0644 -D nvidia_icd_vksc.json %{buildroot}%{_datadir}/vulkansc/icd.d/nvidia_icd.%{_target_cpu}.json
sed -i -e 's|libnvidia-vksc-core|%{_libdir}/libnvidia-vksc-core|g' %{buildroot}%{_datadir}/vulkansc/icd.d/nvidia_icd.%{_target_cpu}.json
install -p -m 0755 -D nvidia-pcc %{buildroot}%{_bindir}/nvidia-pcc
%endif

# Unique libraries
mkdir -p %{buildroot}%{_libdir}/
cp -a lib*GL*_nvidia.so* libcuda*.so* libnv*.so* %{buildroot}%{_libdir}/
mkdir -p %{buildroot}%{_libdir}/vdpau/
cp -a libvdpau_nvidia.so* %{buildroot}%{_libdir}/vdpau/

%if 0%{?fedora} || 0%{?rhel} >= 9
# GBM loader
mkdir -p %{buildroot}%{_libdir}/gbm/
ln -sf ../libnvidia-allocator.so.%{version} %{buildroot}%{_libdir}/gbm/nvidia-drm_gbm.so
%endif

%ifarch x86_64

# NGX Proton/Wine library
mkdir -p %{buildroot}%{_libdir}/nvidia/wine/ngx-builtins/
cp -a *.dll *.exe %{buildroot}%{_libdir}/nvidia/wine/
cp -a  ngx-builtins/*.dll %{buildroot}%{_libdir}/nvidia/wine/ngx-builtins/

%endif

%ifarch x86_64 aarch64

# alternate-install-present file triggers runfile warning
install -m 0755 -d %{buildroot}/usr/lib/nvidia/
install -p -m 0644 %{SOURCE13} %{buildroot}/usr/lib/nvidia/

# Empty?
mkdir -p %{buildroot}%{_sysconfdir}/nvidia/

# OpenCL config
install -p -m 0755 -D nvidia.icd %{buildroot}%{_sysconfdir}/OpenCL/vendors/nvidia.icd

# Binaries
mkdir -p %{buildroot}%{_bindir}
install -p -m 0755 nvidia-{bug-report.sh,debugdump,smi,cuda-mps-control,cuda-mps-server,networking-bug-report.py,ngx-updater,powerd} %{buildroot}%{_bindir}

# Man pages
mkdir -p %{buildroot}%{_mandir}/man1/
install -p -m 0644 nvidia-{smi,cuda-mps-control}*.gz %{buildroot}%{_mandir}/man1/

%if 0%{?fedora} || 0%{?rhel} < 10
# X stuff
install -p -m 0644 -D nvidia-drm-outputclass.conf %{buildroot}%{_sysconfdir}/X11/xorg.conf.d/10-nvidia.conf
install -p -m 0755 -D nvidia_drv.so %{buildroot}%{_libdir}/xorg/modules/drivers/nvidia_drv.so
install -p -m 0755 -D libglxserver_nvidia.so.%{version} %{buildroot}%{_libdir}/xorg/modules/extensions/libglxserver_nvidia.so
%endif

# NVIDIA specific configuration files
mkdir -p %{buildroot}%{_datadir}/nvidia/
install -p -m 0644 nvidia-application-profiles-%{version}-key-documentation \
    %{buildroot}%{_datadir}/nvidia/
install -p -m 0644 nvidia-application-profiles-%{version}-rc \
    %{buildroot}%{_datadir}/nvidia/

# OptiX
install -p -m 0644 nvoptix.bin %{buildroot}%{_datadir}/nvidia/

# Power management via DL, so also for servers
install -p -m 0644 -D %{SOURCE7} %{buildroot}%{_unitdir}/nvidia-powerd.service
install -p -m 0644 -D nvidia-dbus.conf %{buildroot}%{_datadir}/dbus-1/system.d/nvidia-dbus.conf
install -p -m 0644 -D dlsnetparams.csv %{buildroot}%{_datadir}/nvidia/nvidia-powerd/dlsnetparams.csv
install -p -m 0644 -D %{SOURCE8} %{buildroot}%{_udevrulesdir}/60-nvidia-powerd.rules

# Vulkan layer
install -p -m 0644 -D nvidia_layers.json %{buildroot}%{_datadir}/vulkan/implicit_layer.d/nvidia_layers.json

# Install AppData and add modalias provides, do not use appstream-util add-provide as it mangles the xml
install -p -m 0644 -D %{SOURCE40} %{buildroot}%{_metainfodir}/com.nvidia.driver.metainfo.xml
%{SOURCE41} supported-gpus/supported-gpus.json %{buildroot}%{_metainfodir}/com.nvidia.driver.metainfo.xml
mkdir -p %{buildroot}%{_datadir}/pixmaps/
cp %{SOURCE42} %{buildroot}%{_datadir}/pixmaps/

# nvsandboxutils configuration
install -p -m 0644 -D sandboxutils-filelist.json %{buildroot}%{_datadir}/nvidia/files.d/sandboxutils-filelist.json

%if 0%{?rhel} && 0%{?rhel} < 11
mkdir -p %{buildroot}%{_sysconfdir}/dnf/plugins/needs-restarting.d
echo %{name} > %{buildroot}%{_sysconfdir}/dnf/plugins/needs-restarting.d/%{name}.conf
echo %{name}-cuda > %{buildroot}%{_sysconfdir}/dnf/plugins/needs-restarting.d/%{name}-cuda.conf
%else
mkdir -p %{buildroot}%{_datadir}/dnf5/suggest-reboot.d/
echo %{name} > %{buildroot}%{_datadir}/dnf5/suggest-reboot.d/%{name}.conf
echo %{name}-cuda > %{buildroot}%{_datadir}/dnf5/suggest-reboot.d/%{name}-cuda.conf
%endif

%check
# Using appstreamcli: appstreamcli validate --strict
# Icon type local is not supported by appstreamcli for drivers
appstream-util validate --nonet %{buildroot}%{_metainfodir}/com.nvidia.driver.metainfo.xml

%endif

%ifarch x86_64 aarch64

%post common
%systemd_post nvidia-powerd.service

%preun common
%systemd_preun nvidia-powerd.service

%postun common
%systemd_postun nvidia-powerd.service

%endif

%ifarch x86_64 aarch64

%files
%license LICENSE
%doc NVIDIA_Changelog README.txt html supported-gpus/supported-gpus.json
%dir %{_sysconfdir}/nvidia
%{_bindir}/nvidia-ngx-updater
%{_bindir}/nvidia-pcc
%{_metainfodir}/com.nvidia.driver.metainfo.xml
%{_datadir}/nvidia/nvidia-application-profiles*
%{_datadir}/pixmaps/com.nvidia.driver.png
%if 0%{?rhel} && 0%{?rhel} < 11
%config %{_sysconfdir}/dnf/plugins/needs-restarting.d/%{name}.conf
%else
%{_datadir}/dnf5/suggest-reboot.d/%{name}.conf
%endif

%if 0%{?fedora} || 0%{?rhel} < 10
%files -n xorg-x11-nvidia
%config(noreplace) %{_sysconfdir}/X11/xorg.conf.d/10-nvidia.conf
%{_libdir}/xorg/modules/extensions/libglxserver_nvidia.so
%{_libdir}/xorg/modules/drivers/nvidia_drv.so
%endif

%files cuda
%{_sysconfdir}/OpenCL/vendors/*
%{_bindir}/nvidia-cuda-mps-control
%{_bindir}/nvidia-cuda-mps-server
%{_bindir}/nvidia-debugdump
%{_bindir}/nvidia-smi
%{_datadir}/nvidia/files.d/sandboxutils-filelist.json
%{_mandir}/man1/nvidia-cuda-mps-control.1.*
%{_mandir}/man1/nvidia-smi.*
%{_prefix}/lib/nvidia/alternate-install-present
%if 0%{?rhel} && 0%{?rhel} < 11
%config %{_sysconfdir}/dnf/plugins/needs-restarting.d/%{name}-cuda.conf
%else
%{_datadir}/dnf5/suggest-reboot.d/%{name}-cuda.conf
%endif

%endif

%files common
%ifarch x86_64 aarch64
%{_udevrulesdir}/60-nvidia-powerd.rules
%{_unitdir}/nvidia-powerd.service
%{_bindir}/nvidia-bug-report.sh
%{_bindir}/nvidia-networking-bug-report.py
%{_bindir}/nvidia-powerd
%{_datadir}/dbus-1/system.d/nvidia-dbus.conf
%{_datadir}/nvidia/nvidia-powerd
%{_libdir}/libnvidia-cfg.so.1
%{_libdir}/libnvidia-cfg.so.%{version}
%endif
%{_libdir}/libnvidia-gpucomp.so.%{version}
%{_libdir}/libnvidia-ml.so.1
%{_libdir}/libnvidia-ml.so.%{version}
%ifarch aarch64
%{_libdir}/libnvidia-rmapi-tegra.so.%{version}
%endif

%files libs
%{_datadir}/glvnd/egl_vendor.d/10_nvidia.json
%{_datadir}/vulkan/icd.d/nvidia_icd.%{_target_cpu}.json
%if 0%{?fedora} || 0%{?rhel} >= 9
%dir %{_libdir}/gbm
%{_libdir}/gbm/nvidia-drm_gbm.so
%endif
%{_libdir}/libEGL_nvidia.so.0
%{_libdir}/libEGL_nvidia.so.%{version}
%{_libdir}/libGLESv1_CM_nvidia.so.1
%{_libdir}/libGLESv1_CM_nvidia.so.%{version}
%{_libdir}/libGLESv2_nvidia.so.2
%{_libdir}/libGLESv2_nvidia.so.%{version}
%{_libdir}/libGLX_nvidia.so.0
%{_libdir}/libGLX_nvidia.so.%{version}
%{_libdir}/libnvidia-allocator.so.1
%{_libdir}/libnvidia-allocator.so.%{version}
%{_libdir}/libnvidia-eglcore.so.%{version}
%{_libdir}/libnvidia-glcore.so.%{version}
%{_libdir}/libnvidia-glsi.so.%{version}
%{_libdir}/libnvidia-glvkspirv.so.%{version}
%{_libdir}/libnvidia-tls.so.%{version}
%{_libdir}/vdpau/libvdpau_nvidia.so.1
%{_libdir}/vdpau/libvdpau_nvidia.so.%{version}
%ifarch x86_64 aarch64
%{_datadir}/nvidia/nvoptix.bin
%{_datadir}/vulkan/implicit_layer.d/nvidia_layers.json
%{_datadir}/vulkansc/icd.d/nvidia_icd.%{_target_cpu}.json
%{_libdir}/libnvidia-api.so.1
%{_libdir}/libnvidia-ngx.so.1
%{_libdir}/libnvidia-ngx.so.%{version}
%{_libdir}/libnvidia-ngx-builtin-dlssd.so.*
%{_libdir}/libnvidia-present.so.%{version}
%{_libdir}/libnvidia-rtcore.so.%{version}
%{_libdir}/libnvidia-vksc-core.so.1
%{_libdir}/libnvidia-vksc-core.so.%{version}
%{_libdir}/libnvoptix.so.1
%{_libdir}/libnvoptix.so.%{version}
%endif
%ifarch x86_64
%dir %{_libdir}/nvidia
%dir %{_libdir}/nvidia/wine
%dir %{_libdir}/nvidia/wine/ngx-builtins
%{_libdir}/nvidia/wine/ngx-builtins/nvngx_dlssd.dll
%{_libdir}/nvidia/wine/_nvngx.dll
%{_libdir}/nvidia/wine/nvngx.dll
%{_libdir}/nvidia/wine/nvngx_dlssg.dll
%{_libdir}/nvidia/wine/nvngx_update.exe
%endif

%files cuda-libs
%{_libdir}/libcuda.so
%{_libdir}/libcuda.so.1
%{_libdir}/libcuda.so.%{version}
%ifarch aarch64
%{_libdir}/libnvcuextend.so.1
%{_libdir}/libnvcuextend.so.%{version}
%endif
%{_libdir}/libnvcuvid.so
%{_libdir}/libnvcuvid.so.1
%{_libdir}/libnvcuvid.so.%{version}
%{_libdir}/libnvidia-encode.so
%{_libdir}/libnvidia-encode.so.1
%{_libdir}/libnvidia-encode.so.%{version}
%{_libdir}/libnvidia-nvvm.so.4
%{_libdir}/libnvidia-nvvm.so.%{version}
%{_libdir}/libnvidia-opencl.so.1
%{_libdir}/libnvidia-opencl.so.%{version}
%{_libdir}/libnvidia-opticalflow.so.1
%{_libdir}/libnvidia-opticalflow.so.%{version}
%{_libdir}/libnvidia-ptxjitcompiler.so.1
%{_libdir}/libnvidia-ptxjitcompiler.so.%{version}
%{_libdir}/libnvidia-tileiras.so.1
%{_libdir}/libnvidia-tileiras.so.%{version}
%ifarch x86_64 aarch64
%{_libdir}/libcudadebugger.so.1
%{_libdir}/libcudadebugger.so.%{version}
%{_libdir}/libnvidia-nvvm70.so.4
%{_libdir}/libnvidia-sandboxutils.so.1
%{_libdir}/libnvidia-sandboxutils.so.%{version}
%endif
%ifarch x86_64
%if 0%{?rhel} == 8
%{_libdir}/libnvidia-pkcs11.so.%{version}
%else
%{_libdir}/libnvidia-pkcs11-openssl3.so.%{version}
%endif
%endif

%files -n libnvidia-fbc
%{_libdir}/libnvidia-fbc.so.1
%{_libdir}/libnvidia-fbc.so.%{version}

%ifarch x86_64 aarch64

%files -n libnvidia-fmdrv
%{_libdir}/libnvidia-fmdrv.so.1
%{_libdir}/libnvidia-fmdrv.so.%{version}

%files -n libnvidia-imex
%{_libdir}/libnvidia-imex.so.1
%{_libdir}/libnvidia-imex.so.%{version}

%endif

%changelog
* Wed Dec 02 2026 Simone Caronni <negativo17@gmail.com> - 3:620.85.02-1
- Update to 620.85.02.

* Fri Nov 20 2026 Simone Caronni <negativo17@gmail.com> - 3:620.73.04-1
- Update to 620.73.04.

* Wed Nov 04 2026 Simone Caronni <negativo17@gmail.com> - 3:620.70.06-1
- Update to 620.70.06.

* Wed Oct 07 2026 Simone Caronni <negativo17@gmail.com> - 3:615.78.08-1
- Update to 615.78.08.

* Fri Oct 02 2026 Simone Caronni <negativo17@gmail.com> - 3:615.71.09-5
- Add developer_name to AppStream metadata for repository catalogs.

* Wed Sep 30 2026 Simone Caronni <negativo17@gmail.com> - 3:615.71.09-4
- Fix DNF 5 reboot suggestion on Fedora.

* Tue Sep 22 2026 Simone Caronni <negativo17@gmail.com> - 3:615.71.09-3
- Allow installing the packages in images that might not end up on NVIDIA systems (https://anatase.org/).
- Drop presets (also FM and IMEX were in the wrong preset).
- Drop all systemd overrides (not needed with open modules and kernel suspend notifiers).

* Mon Sep 21 2026 Simone Caronni <negativo17@gmail.com> - 3:615.71.09-2
- Enable reboot suggestion for DNF 5:
  https://github.com/rpm-software-management/dnf5/pull/2929

* Thu Sep 10 2026 Simone Caronni <negativo17@gmail.com> - 3:615.71.09-1
- Update to 615.71.09.

* Fri Aug 07 2026 Simone Caronni <negativo17@gmail.com> - 3:610.57.04-1
- Update to 610.57.04.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 3:610.43.03-1
- Update to 610.43.03.

* Mon Jun 22 2026 Simone Caronni <negativo17@gmail.com> - 3:610.43.02-3
- Do not try to run nvidia-powerd when no GPUs are present (thanks Antheas).

* Tue Jun 02 2026 Simone Caronni <negativo17@gmail.com> - 3:610.43.02-2
- Restore cuda-nvml provider.

* Tue May 26 2026 Simone Caronni <negativo17@gmail.com> - 3:610.43.02-1
- Update to 610.43.02.
- Create common package for NN weight support in nvidia-powerd for compute workload.
- Move standalone libnvidia-cfg/gpucomp/ml in common package.

* Tue Apr 28 2026 Simone Caronni <negativo17@gmail.com> - 3:595.71.05-1
- Update to 595.71.05.

* Tue Mar 24 2026 Simone Caronni <negativo17@gmail.com> - 3:595.58.03-1
- Update to 595.58.03.

* Mon Mar 16 2026 Simone Caronni <negativo17@gmail.com> - 3:595.45.04-4
- libGLX_nvidia.so rename breaks nvidia-ctk CDI Vulkan passthrough to containers
  (#195).

* Mon Mar 09 2026 Simone Caronni <negativo17@gmail.com> - 3:595.45.04-3
- Keep config snippets to disable systemd's freeze behavior.

* Mon Mar 09 2026 Simone Caronni <negativo17@gmail.com> - 3:595.45.04-2
- Use kernel suspend notifiers.
- rpmlint fixes.
- Trim changelog.

* Thu Mar 05 2026 Simone Caronni <negativo17@gmail.com> - 3:595.45.04-1
- Update to 595.45.04.

* Sat Jan 24 2026 Simone Caronni <negativo17@gmail.com> - 3:590.48.01-3
- Avoid Vulkan loader warning message.

* Wed Jan 21 2026 Simone Caronni <negativo17@gmail.com> - 3:590.48.01-2
- Use bundled X.org snippet.

* Thu Dec 18 2025 Simone Caronni <negativo17@gmail.com> - 3:590.48.01-1
- Update to 590.48.01.

* Fri Dec 05 2025 Simone Caronni <negativo17@gmail.com> - 3:590.44.01-1
- Update to 590.44.01.
- Drop proprietary modules support (required only for vGPU).

* Fri Nov 07 2025 Simone Caronni <negativo17@gmail.com> - 3:580.105.08-1
- Update to 580.105.08.

* Wed Oct 01 2025 Simone Caronni <negativo17@gmail.com> - 3:580.95.05-1
- Update to 580.95.05.
- Move nvidia-bug-report.sh to nvidia-kmod-common.
- Update tarball script.
- Fix duplicate library in nvidia-driver-libs and libnvidia-gpucomp.

* Thu Sep 11 2025 Simone Caronni <negativo17@gmail.com> - 3:580.82.09-1
- Update to 580.82.09.

* Tue Sep 02 2025 Simone Caronni <negativo17@gmail.com> - 3:580.82.07-2
- Enable missing systemd unit.

* Mon Sep 01 2025 Simone Caronni <negativo17@gmail.com> - 3:580.82.07-1
- Update to 580.82.07.

* Fri Aug 22 2025 Simone Caronni <negativo17@gmail.com> - 3:580.76.05-2
- Update EGl requirements.

* Thu Aug 14 2025 Simone Caronni <negativo17@gmail.com> - 3:580.76.05-1
- Update to 580.76.05.

* Tue Aug 05 2025 Simone Caronni <negativo17@gmail.com> - 3:580.65.06-1
- Update to 580.65.06.

* Wed Jul 23 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64.05-1
- Update to 575.64.05.

* Tue Jul 01 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64.03-1
- Update to 575.64.03.

* Wed Jun 18 2025 Simone Caronni <negativo17@gmail.com> - 3:575.64-1
- Update to 575.64.

* Thu May 29 2025 Simone Caronni <negativo17@gmail.com> - 3:575.57.08-1
- Update to 575.57.08.

* Tue May 20 2025 Simone Caronni <negativo17@gmail.com> - 3:575.51.02-1
- Update to 575.51.02.
- libnvidia-gpucomp is now required by both desktop and CUDA only components.

* Tue May 20 2025 Simone Caronni <negativo17@gmail.com> - 3:570.153.02-1
- Update to 570.153.02.

* Tue Apr 22 2025 Simone Caronni <negativo17@gmail.com> - 3:570.144-1
- Update to 570.144.

* Wed Mar 19 2025 Simone Caronni <negativo17@gmail.com> - 3:570.133.07-1
- Update to 570.133.07.

* Thu Mar 13 2025 Simone Caronni <negativo17@gmail.com> - 3:570.124.04-3
- Remove workaround for system sleep on systemd 256+.

* Wed Mar 12 2025 Simone Caronni <negativo17@gmail.com> - 3:570.124.04-2
- Add DNF4 needs-restarting plugin support.

* Fri Feb 28 2025 Simone Caronni <negativo17@gmail.com> - 3:570.124.04-1
- Update to 570.124.04.

* Sat Feb 08 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.16-2
- Do not build X components for el10+.

* Fri Jan 31 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.16-1
- Update to 570.86.16.

* Mon Jan 27 2025 Simone Caronni <negativo17@gmail.com> - 3:570.86.15-1
- Update to 570.86.15.

* Mon Jan 20 2025 Simone Caronni <negativo17@gmail.com> - 3:565.77-2
- Allow using OpenCL-ICD-Loader in place of ocl-icd.
