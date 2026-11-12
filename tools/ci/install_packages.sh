#!/usr/bin/env bash
# Bound stalled mirrors without accepting incomplete package indexes.
set -euo pipefail

if [ "$#" -eq 0 ]; then
  echo "usage: $0 PACKAGE..." >&2
  exit 2
fi

missing=()
for package in "$@"; do
  if [[ "$(dpkg-query -W -f='${Status}' -- "$package" 2>/dev/null)" != 'install ok installed' ]]; then
    missing+=("$package")
  fi
done
if ((${#missing[@]} == 0)); then
  echo "Required packages are already installed: $*"
  exit 0
fi
set -- "${missing[@]}"

network_options=(
  -o Acquire::Retries=2
  -o Acquire::http::Timeout=30
  -o Acquire::https::Timeout=30
)
update_indexes() {
  sudo timeout --kill-after=15s 5m apt-get "${network_options[@]}" \
    -o APT::Update::Error-Mode=any update
}

# A hosted mirror can serve indexes but stall on every package download.
# Select Ubuntu's official HTTPS archive before either operation; keep the
# same signed-index requirements and leave local or unrelated sources alone.
if [[ "${GITHUB_ACTIONS:-}" == true ]]; then
  hosted='(azure\.archive\.ubuntu\.com|([a-z0-9-]+\.)?ec2\.archive\.ubuntu\.com)'
  for mirror in /etc/apt/apt-mirrors.txt /etc/apt/apt-mirrors-security.txt; do
    if sudo grep -Eq "$hosted" "$mirror" 2>/dev/null; then
      host=archive.ubuntu.com
      [[ "$mirror" == *-security.txt ]] && host=security.ubuntu.com
      sudo sed -i -E "s#https?://$hosted/ubuntu#https://$host/ubuntu#g" "$mirror"
    fi
  done
fi
update_indexes
sudo timeout --kill-after=15s 15m apt-get "${network_options[@]}" install -y --no-install-recommends "$@"
