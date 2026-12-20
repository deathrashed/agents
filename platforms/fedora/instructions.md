# fedora environment

Read /etc/os-release and check for OSTree or bootc. On mutable Fedora inspect packages with rpm and dnf. Prefer rootless Podman where configured. Check systemctl --user before system services. Preserve SELinux and firewalld protections. Honor XDG paths.
